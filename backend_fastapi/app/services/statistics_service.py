"""
统计服务

提供各类统计数据，包括组件映射的技术标签分布等
"""

from typing import Dict, List
from sqlmodel import Session, select, func

from app.models.attack_models import (
    AttackMapping,
    AttackTechnique,
    AttackTactic,
    AttackTechniqueTacticLink,
)


def get_technique_distribution(db: Session) -> Dict:
    """
    获取组件映射的技术标签分布统计

    统计每个技术被多少个组件映射，返回饼状图所需的数据

    Returns:
        统计数据字典，包含：
        - total_mappings: 总映射数
        - technique_distribution: 技术分布列表，按映射数量降序排列
        - tactic_distribution: 战术分布列表（基于映射技术的战术）
        - top_techniques: 映射数量最多的前10个技术
    """
    # 1. 统计每个技术的映射数量
    technique_count_query = (
        select(
            AttackMapping.technique_id,
            func.count(AttackMapping.id).label("count"),
        )
        .group_by(AttackMapping.technique_id)
        .order_by(func.count(AttackMapping.id).desc())
    )
    technique_counts = db.exec(technique_count_query).all()

    # 2. 获取技术名称和所属战术
    technique_ids = [row.technique_id for row in technique_counts]
    techniques_query = select(AttackTechnique).where(
        AttackTechnique.technique_id.in_(technique_ids)
    )
    techniques = db.exec(techniques_query).all()
    techniques_dict = {t.technique_id: t for t in techniques}

    # 3. 获取技术-战术关联
    tactic_links_query = select(AttackTechniqueTacticLink).where(
        AttackTechniqueTacticLink.technique_id.in_(technique_ids)
    )
    tactic_links = db.exec(tactic_links_query).all()

    # 4. 获取战术信息
    tactic_ids = list(set([link.tactic_id for link in tactic_links]))
    tactics_query = select(AttackTactic).where(AttackTactic.tactic_id.in_(tactic_ids))
    tactics = db.exec(tactics_query).all()
    tactics_dict = {t.tactic_id: t for t in tactics}

    # 5. 构建技术分布数据
    technique_distribution = []
    tactic_distribution_dict: Dict[str, int] = {}

    for row in technique_counts:
        tech_id = row.technique_id
        count = row.count
        tech = techniques_dict.get(tech_id)
        if not tech:
            continue

        technique_distribution.append({
            "technique_id": tech_id,
            "technique_name": tech.technique_name,
            "mapping_count": count,
            "description": tech.mitre_description[:200] + "..." if tech.mitre_description and len(tech.mitre_description) > 200 else tech.mitre_description,
        })

        # 统计每个战术的映射数量
        for link in tactic_links:
            if link.technique_id == tech_id:
                tactic = tactics_dict.get(link.tactic_id)
                if tactic:
                    tactic_name = tactic.tactic_name_en or tactic.tactic_id
                    if tactic_name in tactic_distribution_dict:
                        tactic_distribution_dict[tactic_name] += count
                    else:
                        tactic_distribution_dict[tactic_name] = count

    # 6. 构建战术分布数据（按数量降序）
    tactic_distribution = [
        {"tactic_name": name, "count": count}
        for name, count in sorted(
            tactic_distribution_dict.items(), key=lambda x: x[1], reverse=True
        )
    ]

    # 7. 计算总数
    total_mappings = sum(row.count for row in technique_counts)

    # 8. 获取前10个技术（用于排行榜）
    top_techniques = technique_distribution[:10]

    return {
        "total_mappings": total_mappings,
        "total_techniques": len(technique_counts),
        "technique_distribution": technique_distribution,
        "tactic_distribution": tactic_distribution,
        "top_techniques": top_techniques,
    }


def get_tactic_api_distribution(db: Session) -> List[Dict]:
    """
    获取每个战术下组件映射 API 的分布

    Returns:
        战术 API 分布列表
    """
    # 1. 获取所有战术
    tactics_query = select(AttackTactic)
    tactics = db.exec(tactics_query).all()

    # 2. 获取所有技术-战术关联
    links_query = select(AttackTechniqueTacticLink)
    all_links = db.exec(links_query).all()

    # 3. 获取每个技术的映射数量
    technique_count_query = (
        select(
            AttackMapping.technique_id,
            func.count(AttackMapping.id).label("count"),
        )
        .group_by(AttackMapping.technique_id)
    )
    technique_counts = db.exec(technique_count_query).all()
    technique_count_dict = {row.technique_id: row.count for row in technique_counts}

    # 4. 按战术分组统计
    result = []
    for tactic in sorted(tactics, key=lambda t: t.tactic_id):
        tactic_technique_ids = [
            link.technique_id for link in all_links if link.tactic_id == tactic.tactic_id
        ]
        total_count = sum(
            technique_count_dict.get(tech_id, 0) for tech_id in tactic_technique_ids
        )

        result.append({
            "tactic_id": tactic.tactic_id,
            "tactic_name_en": tactic.tactic_name_en,
            "tactic_name_cn": tactic.tactic_name_cn,
            "api_count": total_count,
            "technique_count": len(tactic_technique_ids),
        })

    return sorted(result, key=lambda x: x["api_count"], reverse=True)