"""
测试 MITRE 更新功能
"""
import asyncio
import logging
import sys

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

from sqlmodel import Session, select
from app.core.database import db_manager
from app.services.mitre import MitreUpdateService, MitreConfig
from app.models.attack_models import AttackTactic, AttackTechnique, AttackTechniqueTacticLink


async def test_mitre_update():
    """测试 MITRE 数据更新"""
    print("=" * 60)
    print("开始测试 MITRE 数据更新功能")
    print("=" * 60)

    # 创建数据库会话
    db = db_manager.create_session()
    try:
        # 创建更新服务
        config = MitreConfig()
        service = MitreUpdateService(db, config)

        # 检查当前状态
        print("\n[1] 检查更新状态...")
        status = service.get_status()
        print(f"    当前状态: {status}")

        # 检查现有数据
        print("\n[2] 检查现有数据...")
        tactics_count = len(db.exec(select(AttackTactic)).all())
        techniques_count = len(db.exec(select(AttackTechnique)).all())
        links_count = len(db.exec(select(AttackTechniqueTacticLink)).all())
        print(f"    现有战术: {tactics_count} 条")
        print(f"    现有技术: {techniques_count} 条")
        print(f"    现有关联: {links_count} 条")

        # 执行更新（使用缓存）
        print("\n[3] 执行 MITRE 数据更新...")
        try:
            stats = await service.run_update(use_cache=True, batch_size=100)
            print(f"\n[4] 更新完成！")
            print(f"    战术: 新增 {stats.tactics_added}, 更新 {stats.tactics_updated}, 删除 {stats.tactics_deleted}")
            print(f"    技术: 新增 {stats.techniques_added}, 更新 {stats.techniques_updated}, 删除 {stats.techniques_deleted}")
            print(f"    关联: 新增 {stats.links_added}, 删除 {stats.links_deleted}")
        except Exception as e:
            print(f"\n[4] 更新失败: {str(e)}")
            import traceback
            traceback.print_exc()
            db.rollback()
            return False

        # 验证更新结果
        print("\n[5] 验证更新结果...")
        tactics_count = len(db.exec(select(AttackTactic)).all())
        techniques_count = len(db.exec(select(AttackTechnique)).all())
        links_count = len(db.exec(select(AttackTechniqueTacticLink)).all())
        print(f"    战术: {tactics_count} 条")
        print(f"    技术: {techniques_count} 条")
        print(f"    关联: {links_count} 条")

        # 抽样检查数据
        print("\n[6] 抽样检查数据...")
        # 检查战术
        sample_tactic = db.exec(select(AttackTactic).limit(1)).first()
        if sample_tactic:
            print(f"    战术示例: {sample_tactic.tactic_id} - {sample_tactic.tactic_name_en}")

        # 检查技术
        sample_technique = db.exec(select(AttackTechnique).limit(1)).first()
        if sample_technique:
            print(f"    技术示例: {sample_technique.technique_id} - {sample_technique.technique_name}")
            print(f"        - mitre_detection: {'已填充' if sample_technique.mitre_detection else 'NULL'}")
            print(f"        - mitre_mitigation: {'已填充' if sample_technique.mitre_mitigation else 'NULL'}")

        # 检查子技术
        sub_technique = db.exec(
            select(AttackTechnique).where(AttackTechnique.is_sub_technique == True).limit(1)
        ).first()
        if sub_technique:
            print(f"    子技术示例: {sub_technique.technique_id} - {sub_technique.technique_name}")
            print(f"        - parent_technique_id: {sub_technique.parent_technique_id}")

        db.commit()

    except Exception as e:
        print(f"\n发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
    return True


if __name__ == "__main__":
    result = asyncio.run(test_mitre_update())
    sys.exit(0 if result else 1)