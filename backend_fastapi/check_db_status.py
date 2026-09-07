"""
检查当前数据库状态
"""
from sqlmodel import Session, select
from app.core.database import db_manager
from app.models.attack_models import AttackTactic, AttackTechnique, AttackTechniqueTacticLink


def main():
    db = db_manager.create_session()
    try:
        # 检查当前战术
        tactics = db.exec(select(AttackTactic)).all()
        print("=" * 60)
        print(f"当前数据库中的战术 (共 {len(tactics)} 条)")
        print("=" * 60)
        for t in sorted(tactics, key=lambda x: x.tactic_id or ''):
            print(f"  {t.tactic_id:10} | {t.tactic_name_en}")

        print()

        # 检查技术
        techniques = db.exec(select(AttackTechnique)).all()
        print("=" * 60)
        print(f"当前数据库中的技术 (共 {len(techniques)} 条)")
        print("=" * 60)

        # 统计子技术
        parent_count = sum(1 for t in techniques if not t.is_sub_technique)
        sub_count = sum(1 for t in techniques if t.is_sub_technique)
        print(f"  父技术: {parent_count}")
        print(f"  子技术: {sub_count}")

        # 检查关联
        links = db.exec(select(AttackTechniqueTacticLink)).all()
        print()
        print("=" * 60)
        print(f"当前数据库中的技术-战术关联 (共 {len(links)} 条)")
        print("=" * 60)

    finally:
        db.close()


if __name__ == "__main__":
    main()