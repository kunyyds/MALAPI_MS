"""
翻译 AttackTechnique 表的 description 字段为中文

使用 DeepSeek API 进行批量翻译
"""

import os
import sys
from typing import Optional

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlmodel import Session, select
from app.core.config import get_settings
from app.models.attack_models import AttackTechnique
import httpx
import asyncio


class DeepSeekTranslator:
    """DeepSeek API 翻译器"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"

    async def translate(self, text: str) -> Optional[str]:
        """翻译单个文本"""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    self.base_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "deepseek-chat",
                        "messages": [
                            {
                                "role": "system",
                                "content": "你是一个专业的技术翻译助手。请将以下MITRE ATT&CK技术描述翻译为中文，保持专业术语准确, 和原始文本中的超链接完整。",
                            },
                            {"role": "user", "content": text},
                        ],
                    },
                )
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"]
        except Exception as e:
            print(f"翻译失败: {e}")
            return None


async def translate_descriptions():
    """翻译所有技术描述"""
    # 1. 获取 API Key
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        print("错误: 请设置 DEEPSEEK_API_KEY 环境变量")
        sys.exit(1)

    # 2. 连接数据库
    from app.core.database import db_manager

    success_count = 0
    fail_count = 0
    skip_count = 0

    with db_manager.get_session() as db:
        # 3. 查询所有需要翻译的记录
        query = select(AttackTechnique).where(AttackTechnique.description != None)
        techniques = db.exec(query).all()

        print(f"找到 {len(techniques)} 条需要翻译的记录")

        translator = DeepSeekTranslator(api_key)

        # 4. 批量翻译并更新

        for i, technique in enumerate(techniques, 1):
            original_desc = technique.description

            # 检查是否已经是中文（简单判断）
            if any("\u4e00" <= char <= "\u9fff" for char in str(original_desc or "")):
                print(
                    f"[{i}/{len(techniques)}] 跳过 (已是中文): {technique.technique_id}"
                )
                skip_count += 1
                continue

            print(f"[{i}/{len(techniques)}] 翻译: {technique.technique_id}")

            # 翻译
            translated = await translator.translate(original_desc)

            if translated:
                # 更新数据库
                technique.description = translated
                db.add(technique)
                print(f"  -> {translated[:50]}...")
                success_count += 1
            else:
                print(f"  -> 翻译失败")
                fail_count += 1

            # 每10条提交一次
            if i % 10 == 0:
                print(f"  已翻译 {i} 条记录")

        # 最终提交，交由get_seesion()管理事务
        # db.commit()

    # 5. 输出统计
    print("\n翻译完成:")
    print(f"  成功: {success_count}")
    print(f"  失败: {fail_count}")
    print(f"  跳过: {skip_count}")


if __name__ == "__main__":
    asyncio.run(translate_descriptions())
