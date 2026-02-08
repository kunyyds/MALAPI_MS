"""
组件详情服务

提供获取组件详细信息及映射技术列表的业务逻辑
提供获取单样本下组件信息列表的业务逻辑
"""

from typing import Dict, List, Optional
from sqlmodel import Session, select, delete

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
    components_query = select(MalAPIFunction).where(MalAPIFunction.hash_id == hash_id)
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


def update_or_insert_component(
    db: Session,
    cpp_code: str,
    manifest_json_data: dict,
) -> Dict:
    """
    更新或插入组件信息

    Args:
        db: 数据库会话
        cpp_code: C++ 源代码字符串
        manifest_json_data: 组件信息字典，包含以下字段：
            - hash_id: 样本的 hash 值
            - alias: 组件别名（用于定位）
            - summary: 组件摘要
            - root_function: 根函数
            - mapped_techniques: 映射的技术ID列表
            - cpp_filepath: C++ 文件路径（可选）
            - status: 组件状态（可选）
            - tries: 尝试次数（可选）
            - manifest_json: manifest JSON 的文本内容

    Returns:
        操作结果字典，包含 success, component_id, hash_id, alias, action, message

    Raises:
        ValueError: 如果数据格式错误
    """
    # TODO: 后续可能扩展支持其他表的更新

    # 1. 验证必需字段
    hash_id = manifest_json_data.get("hash_id")
    alias = manifest_json_data.get("alias")
    mapped_techniques = manifest_json_data.get("mapped_techniques", [])

    if not hash_id or not alias:
        raise ValueError("manifest_json_data 必须包含 hash_id 和 alias 字段")

    # 2. 使用 hash_id + alias 定位现有组件
    component_query = select(MalAPIFunction).where(
        (MalAPIFunction.hash_id == hash_id) & (MalAPIFunction.alias == alias)
    )
    existing_component = db.exec(component_query).first()

    action = "inserted"

    if existing_component:
        # 组件存在，执行更新
        action = "updated"

        # 更新组件字段（不包括 cpp_code 和日期）
        existing_component.alias = alias
        existing_component.root_function = manifest_json_data.get("root_function")
        existing_component.summary = manifest_json_data.get("summary")
        existing_component.manifest_json = manifest_json_data.get("manifest_json")
        existing_component.cpp_filepath = manifest_json_data.get("cpp_filepath")
        existing_component.status = manifest_json_data.get("status", "ok")
        existing_component.tries = manifest_json_data.get("tries", 1)
        # 更新 updated_at 时间戳
        import datetime

        existing_component.updated_at = datetime.datetime.now()

        db.add(existing_component)

        # 更新 attack_mappings 映射关系
        # 先删除该组件的旧映射
        old_mappings_query = select(AttackMapping).where(
            AttackMapping.function_id == existing_component.id
        )
        db.delete(old_mappings_query)
        # TODO 是否需要先查询再删除，或者直接 delete 语句删除
        # 根据传入的 mapped_techniques 创建新映射
        for tech in mapped_techniques:
            new_mapping = AttackMapping(
                function_id=existing_component.id,
                technique_id=tech.get("technique_id"),
            )
            db.add(new_mapping)

        component_id = existing_component.id

    else:
        # 组件不存在，执行插入
        import datetime

        new_component = MalAPIFunction(
            hash_id=hash_id,
            alias=alias,
            root_function=manifest_json_data.get("root_function"),
            summary=manifest_json_data.get("summary"),
            cpp_code=cpp_code,  # 插入时包含 cpp_code
            cpp_filepath=manifest_json_data.get("cpp_filepath"),
            manifest_json=manifest_json_data.get("manifest_json"),
            status=manifest_json_data.get("status", "ok"),
            tries=manifest_json_data.get("tries", 1),
            created_at=datetime.datetime.now(),
            updated_at=datetime.datetime.now(),
        )
        db.add(new_component)

        # 创建 attack_mappings 映射关系
        component_id = None  # 临时占位，flush 后获取
        db.flush()  # 确保获取 ID

        component_id = new_component.id

        # 根据传入的 mapped_techniques 创建新映射
        for tech in mapped_techniques:
            new_mapping = AttackMapping(
                function_id=component_id,
                technique_id=tech.get("technique_id"),
            )
            db.add(new_mapping)

    # TODO 是否需要手动提交
    # 5. 提交事务
    db.commit()

    # 6. 返回结果
    return {
        "success": True,
        "component_id": component_id,
        "hash_id": hash_id,
        "alias": alias,
        "action": action,
        "message": f"组件信息 {action} 成功",
    }
