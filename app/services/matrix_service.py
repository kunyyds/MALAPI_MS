"""
矩阵服务 - 战术-技术映射业务逻辑
"""

from typing import Dict, List
from sqlmodel import func, select, Session

from app.models.attack_models import AttackTactic, AttackTechnique, AttackMapping


def get_matrix_data(db: Session) -> Dict[str, dict]:
    """
    获取战术-技术映射矩阵，包含父子技术层级

    返回格式：
    {
      "TA0001": {
        "tactic_name_en": "Initial Access",
        "tactic_name_cn": "初始访问",
        "techniques": [
          {
            "id": "T1190",
            "name": "Exploit Public-Facing Application",
            "api_count": 0,
            "sub_techniques": [
              {
                "id": "T1190.001",
                "name": "...",
                "api_count": 0
              }
            ]
          }
        ]
      }
    }

    Args:
        db: 数据库会话

    Returns:
        战术-技术映射字典（包含子技术层级）
    """
    result: Dict[str, dict] = {}

    # 批量查询所有技术的 API count（性能优化，避免 N+1 查询问题）
    count_query = select(
        AttackMapping.technique_id, func.count(AttackMapping.id).label("count")
    ).group_by(AttackMapping.technique_id)

    api_counts = {row.technique_id: row.count for row in db.exec(count_query).all()}

    # 查询所有战术
    tactics_statement = select(AttackTactic)
    tactics = db.exec(tactics_statement).all()

    for tactic in tactics:
        # 只查询父技术（is_sub_technique = False）
        parent_techniques = [
            tech for tech in tactic.techniques if not tech.is_sub_technique
        ]

        techniques_data = []
        for parent_tech in parent_techniques:
            # 从缓存中获取 api_count
            api_count = api_counts.get(parent_tech.technique_id, 0)

            # 构建子技术列表
            sub_techniques_data = []
            for sub_tech in parent_tech.sub_techniques:
                sub_api_count = api_counts.get(sub_tech.technique_id, 0)
                sub_techniques_data.append(
                    {
                        "id": sub_tech.technique_id,
                        "name": sub_tech.technique_name,
                        "api_count": sub_api_count,
                    }
                )

            # 构建父技术对象
            technique_data = {
                "id": parent_tech.technique_id,
                "name": parent_tech.technique_name,
                "api_count": api_count,
                "sub_techniques": sub_techniques_data,
            }

            techniques_data.append(technique_data)

        result[tactic.tactic_id] = {
            "tactic_name_en": tactic.tactic_name_en,
            "tactic_name_cn": tactic.tactic_name_cn,
            "techniques": techniques_data,
        }

    return result
