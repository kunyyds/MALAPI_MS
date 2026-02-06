"""
组件详情服务

提供获取组件详细信息及映射技术列表的业务逻辑
提供获取单样本下组件信息列表的业务逻辑
"""

from typing import Dict, List, Optional
from sqlmodel import Session, select

from app.models.attack_models import MalAPIFunction, AttackMapping, AttackTechnique


def get_component_details(db: Session, component_id: int) -> Optional[Dict]:
    """
    获取组件详情及映射技术列表

    Args:
        db: 数据库会话
        component_id: 组件ID（MalAPIFunction 的主键 id）

    Returns:
        组件详情字典，包含组件信息和映射技术列表。
        如果组件不存在，返回 None。
    """
    # 1. 查询组件
    component_query = select(MalAPIFunction).where(MalAPIFunction.id == component_id)
    component = db.exec(component_query).first()
    if not component:
        return None

    # 2. 查询映射的技术列表
    mappings_query = (
        select(AttackMapping, AttackTechnique)
        .join(
            AttackTechnique, AttackMapping.technique_id == AttackTechnique.technique_id
        )
        .where(AttackMapping.function_id == component_id)
    )
    mappings = db.exec(mappings_query).all()

    # 构建技术列表
    mapped_techniques = []
    for mapping, technique in mappings:
        mapped_techniques.append(
            {
                "technique_id": technique.technique_id,
                "technique_name": technique.technique_name,
            }
        )

    # 3. 构建返回数据
    return {
        "id": component.id,
        "hash_id": component.hash_id,
        "alias": component.alias,
        "root_function": component.root_function,
        "summary": component.summary,
        "cpp_code": component.cpp_code,
        "cpp_filepath": component.cpp_filepath,
        "manifest_json": component.manifest_json,
        "tries": component.tries,
        "status": component.status,
        "created_at": (
            component.created_at.isoformat() if component.created_at else None
        ),
        "updated_at": (
            component.updated_at.isoformat() if component.updated_at else None
        ),
        "mapped_techniques": mapped_techniques,
    }


def get_components_by_hash_id(db: Session, hash_id: str) -> Dict:
    """
    根据 hash_id 查询组件列表

    Args:
        db: 数据库会话
        hash_id: 组件的 hash_id 值

    Returns:
        组件列表字典，包含 hash_id、组件列表和总数。
    """
    # 1. 查询匹配 hash_id 的所有组件
    components_query = select(MalAPIFunction).where(
        MalAPIFunction.hash_id == hash_id
    )
    components = db.exec(components_query).all()

    # 2. 为每个组件构建详细信息
    component_list = []
    for component in components:
        # 查询每个组件映射的技术列表
        mappings_query = (
            select(AttackMapping, AttackTechnique)
            .join(
                AttackTechnique,
                AttackMapping.technique_id == AttackTechnique.technique_id,
            )
            .where(AttackMapping.function_id == component.id)
        )
        mappings = db.exec(mappings_query).all()

        # 构建技术列表
        mapped_techniques = []
        for mapping, technique in mappings:
            mapped_techniques.append(
                {
                    "technique_id": technique.technique_id,
                    "technique_name": technique.technique_name,
                }
            )

        # 构建组件信息
        component_list.append(
            {
                "id": component.id,
                # "hash_id": component.hash_id,
                "alias": component.alias,
                "root_function": component.root_function,
                "summary": component.summary,
                "cpp_filepath": component.cpp_filepath,
                # "manifest_json": component.manifest_json,
                "tries": component.tries,
                "status": component.status,
                "created_at": (
                    component.created_at.isoformat() if component.created_at else None
                ),
                "updated_at": (
                    component.updated_at.isoformat() if component.updated_at else None
                ),
                "mapped_techniques": mapped_techniques,
            }
        )

    # 3. 构建返回数据
    return {
        "hash_id": hash_id,
        "components": component_list,
        "total_count": len(component_list),
    }
