"""
技术详情服务

提供获取技术详细信息及关联组件列表的业务逻辑
"""

from typing import Dict, List, Optional
from sqlmodel import Session, select

from app.models.attack_models import AttackTechnique, AttackMapping, MalAPIFunction


def _get_components_for_technique(
    db: Session, technique_id: str
) -> List[Dict[str, object]]:
    """
    获取指定技术的映射组件列表

    Args:
        db: 数据库会话
        technique_id: 技术ID

    Returns:
        组件列表，每个组件包含 id, hash_id, alias, summary, source_technique_id
    """
    # TODO 联表查询优化
    query = (
        select(AttackMapping, MalAPIFunction)
        .join(MalAPIFunction, AttackMapping.function_id == MalAPIFunction.id)
        .where(AttackMapping.technique_id == technique_id)
    )
    results = db.exec(query).all()

    components = []
    for mapping, func in results:
        components.append(
            {
                "id": func.id,
                "hash_id": func.hash_id,
                "alias": func.alias,
                "summary": func.summary,
                "source_technique_id": technique_id,
            }
        )
    return components


def get_technique_details(db: Session, tech_id: str) -> Optional[Dict]:
    """
    获取技术详情及关联组件列表

    Args:
        db: 数据库会话
        tech_id: 技术ID（如 T1027 或 T1027.001）

    Returns:
        技术详情字典，包含技术信息、关联战术、映射组件列表。
        如果技术不存在，返回 None。
    """
    # 1. 查询技术
    technique_query = select(AttackTechnique).where(
        AttackTechnique.technique_id == tech_id
    )
    technique = db.exec(technique_query).first()
    if not technique:
        return None

    # 2. 获取关联的战术
    tactics = [
        {"tactic_id": t.tactic_id, "tactic_name_en": t.tactic_name_en}
        for t in technique.tactics
    ]

    # 3. 获取映射的组件
    components = _get_components_for_technique(db, tech_id)

    # 4. 如果是父技术，递归获取子技术组件并合并
    sub_techniques_summary = []
    if not technique.is_sub_technique and technique.sub_techniques:
        for sub_tech in technique.sub_techniques:
            sub_components = _get_components_for_technique(db, sub_tech.technique_id)
            # 合并子技术组件
            components.extend(sub_components)
            # 添加子技术汇总信息
            sub_techniques_summary.append(
                {
                    "technique_id": sub_tech.technique_id,
                    "technique_name": sub_tech.technique_name,
                    "component_count": len(sub_components),
                }
            )

    # 5. 构建返回数据
    return {
        "technique_id": technique.technique_id,
        "technique_name": technique.technique_name,
        "is_sub_technique": technique.is_sub_technique,
        "parent_technique_id": technique.parent_technique_id,
        "description": technique.description,
        "mitre_description": technique.mitre_description,
        "mitre_url": technique.mitre_url,
        "mitre_detection": technique.mitre_detection,
        "mitre_mitigation": technique.mitre_mitigation,
        "stix_id": technique.stix_id,
        "platforms": technique.platforms,
        "tactics": tactics,
        "mapped_components": components,
        "total_component_count": len(components),
        "sub_techniques_summary": (
            sub_techniques_summary if sub_techniques_summary else None
        ),
    }
