"""
矩阵服务 - 战术-技术映射业务逻辑
"""

from typing import Dict, List, Optional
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

        # 按 api_count 从大到小排序技术列表
        techniques_data.sort(key=lambda x: x["api_count"], reverse=True)

        result[tactic.tactic_id] = {
            "tactic_name_en": tactic.tactic_name_en,
            "tactic_name_cn": tactic.tactic_name_cn,
            "techniques": techniques_data,
        }

    return result


def get_tactic_details(db: Session, tactic_id: str) -> Optional[Dict]:
    """
    获取指定战术的详细信息及技术列表

    Args:
        db: 数据库会话
        tactic_id: 战术ID（如 TA0001）

    Returns:
        战术详情字典，包含战术信息、技术列表和统计信息。
        如果战术不存在，返回 None。
    """
    # 1. 查询指定战术
    tactic_query = select(AttackTactic).where(AttackTactic.tactic_id == tactic_id)
    tactic = db.exec(tactic_query).first()

    if not tactic:
        return None

    # 2. 批量查询所有技术的 API count（复用 get_matrix_data 的逻辑）
    count_query = select(
        AttackMapping.technique_id, func.count(AttackMapping.id).label("count")
    ).group_by(AttackMapping.technique_id)
    api_counts = {row.technique_id: row.count for row in db.exec(count_query).all()}

    # 3. 获取该战术的所有技术（包括子技术）
    techniques_data = []

    # 遍历该战术的所有技术
    for tech in tactic.techniques:
        # 从缓存中获取 api_count
        api_count = api_counts.get(tech.technique_id, 0)

        # 构建子技术列表
        sub_techniques_data = []
        for sub_tech in tech.sub_techniques:
            sub_api_count = api_counts.get(sub_tech.technique_id, 0)
            sub_techniques_data.append(
                {
                    "id": sub_tech.technique_id,
                    "name": sub_tech.technique_name,
                    "api_count": sub_api_count,
                }
            )

        # 构建技术数据
        technique_data = {
            "id": tech.technique_id,
            "name": tech.technique_name,
            "is_sub_technique": tech.is_sub_technique,
            "api_count": api_count,
            "sub_techniques": sub_techniques_data,
        }

        techniques_data.append(technique_data)

    # 4. 计算总数
    total_technique_count = len(techniques_data)
    total_api_count = sum(tech["api_count"] for tech in techniques_data)

    # 5. 构建返回数据
    return {
        "tactic_id": tactic.tactic_id,
        "tactic_name_en": tactic.tactic_name_en,
        "tactic_name_cn": tactic.tactic_name_cn,
        "description": tactic.description,
        "stix_id": tactic.stix_id,
        "techniques": techniques_data,
        "total_technique_count": total_technique_count,
        "total_api_count": total_api_count,
    }
