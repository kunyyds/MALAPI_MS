"""
矩阵服务 - 战术-技术映射业务逻辑
"""
from typing import Dict, List
from sqlmodel import func, select, Session

from app.models.attack_models import AttackTactic, AttackTechnique, AttackMapping

def get_matrix_data(db: Session) -> Dict[str, dict]:
    """
    获取战术-技术映射矩阵

    返回格式：
    {
      "TA0001": {
        "tactic_name_en": "Initial Access",
        "tactic_name_cn": "初始访问",
        "techniques": [
          {
            "id": "T1190",
            "name": "Exploit Public-Facing Application",
            "api_count": 0
          }
        ]
      }
    }

    Args:
        db: 数据库会话

    Returns:
        战术-技术映射字典
    """
    result: Dict[str, dict] = {}

    # 无需手动获取数据库会话，使用上下文管理器自动处理
    # 查询所有战术
    tactics_statement = select(AttackTactic)
    tactics = db.exec(tactics_statement).all()

    for tactic in tactics:
        # 查询该战术下的所有技术
        techniques_data = []
        for tech in tactic.techniques:
            # 查询该技术在映射表中的记录数
            count_statement = select(func.count(AttackMapping.id)).where(
                AttackMapping.technique_id == tech.technique_id
            )
            api_count = db.exec(count_statement).one()

            techniques_data.append({
                "id": tech.technique_id,
                "name": tech.technique_name,
                "api_count": api_count
            })

        result[tactic.tactic_id] = {
            "tactic_name_en": tactic.tactic_name_en,
            "tactic_name_cn": tactic.tactic_name_cn,
            "techniques": techniques_data
        }

    return result
