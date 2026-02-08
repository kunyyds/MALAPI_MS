"""
大模型服务

提供调用 DeepSeek API 进行代码分析、翻译等功能
"""

import os
import json
from datetime import datetime
from typing import Optional, Dict, Any

import httpx


class DeepSeekClient:
    """DeepSeek API 客户端"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        self.base_url = "https://api.deepseek.com/v1/chat/completions"

    async def chat(self, messages: list, **kwargs) -> Dict[str, Any]:
        """
        调用 DeepSeek Chat API

        Args:
            messages: 对话消息列表
            **kwargs: 额外参数（如 model, temperature 等）

        Returns:
            API 响应结果
        """
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY 未设置")

        payload = {
            "model": kwargs.get("model", "deepseek-chat"),
            "messages": messages,
        }

        # 添加可选参数
        if "temperature" in kwargs:
            payload["temperature"] = kwargs["temperature"]
        if "max_tokens" in kwargs:
            payload["max_tokens"] = kwargs["max_tokens"]

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    self.base_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
                response.raise_for_status()
                result = response.json()
                return result
        except httpx.HTTPStatusError as e:
            raise Exception(
                f"DeepSeek API 请求失败: {e.response.status_code} - {e.response.text}"
            )
        except httpx.RequestError as e:
            raise Exception(f"DeepSeek API 请求错误: {str(e)}")


async def analyze_cpp_code(code: str, component_info: Dict) -> Optional[Dict]:
    """
    分析 C++ 代码并返回结构化结果

    Args:
        code: C++ 源代码
        component_info: 组件信息字典（包含 hash_id, alias 等）

    Returns:
        分析结果字典，包含 component_id, analysis, metadata
    """
    # 构建 system 提示词
    system_prompt = """你是一个专业的代码分析助手。请分析以下C++代码，解释其功能、主要函数、用途和安全注意事项。

请以JSON格式返回结果，包含以下字段：
{
    "summary": "代码功能的简要概述（1-2句话）",
    "key_functions": ["函数名1", "函数名2"],
    "purpose": "该函数的主要用途和目标",
    "security_notes": "安全相关的注意事项（如果适用）",
    "explanation": "详细的代码解释，包括逻辑流程和数据流"
}

确保返回的是纯JSON格式，不要包含其他解释文字。"""

    # 构建 user 消息
    user_message = f"""请分析以下C++代码：

组件信息：
- Hash ID: {component_info.get('hash_id', 'N/A')}
- Alias: {component_info.get('alias', 'N/A')}
- Summary: {component_info.get('summary', 'N/A')}

代码：
```cpp
{code}
```"""

    client = DeepSeekClient(api_key="sk-37f3cc1278164a4f954e82a46ca930c4")

    try:
        result = await client.chat(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=0.3,  # 降低温度以获得更确定性的结果
        )

        # 解析响应
        content = result["choices"][0]["message"]["content"]

        # 尝试解析 JSON
        # 清理可能的 markdown 代码块标记
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

        analysis = json.loads(content)

        return {
            "component_id": component_info.get("id"),
            "hash_id": component_info.get("hash_id"),
            "alias": component_info.get("alias"),
            "analysis": analysis,
            "metadata": {
                "model": result.get("model", "deepseek-chat"),
                "tokens_used": result.get("usage", {}).get("total_tokens", 0),
                "timestamp": datetime.utcnow().isoformat() + "Z",
            },
        }

    except json.JSONDecodeError as e:
        raise Exception(f"解析分析结果失败，不是有效的JSON: {e}")
    except Exception as e:
        raise Exception(f"代码分析失败: {str(e)}")
