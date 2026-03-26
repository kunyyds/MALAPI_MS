from typing import Dict, List, Optional
from sqlmodel import Session, select

from app.models.attack_models import (
    MalAPIFunction,
    AttackMapping,
    AttackTechnique,
    FunctionChild,
)


def get_components_summary_from_db(db: Session, hash_id: str) -> List[Dict]:
    components_query = select(MalAPIFunction).where(MalAPIFunction.hash_id == hash_id)
    components = db.exec(components_query).all()

    result = []
    for component in components:
        attack_mappings = _get_attack_mappings_for_component(db, component.id)
        children_aliases = _get_children_aliases(db, component.id)

        result.append(
            {
                "alias": component.alias,
                "root_function": component.root_function,
                "attack_mappings": attack_mappings,
                "children_aliases": children_aliases,
            }
        )

    return result


def _get_attack_mappings_for_component(db: Session, component_id: int) -> List[Dict]:
    mappings_query = (
        select(AttackMapping, AttackTechnique)
        .join(
            AttackTechnique, AttackMapping.technique_id == AttackTechnique.technique_id
        )
        .where(AttackMapping.function_id == component_id)
    )
    mappings = db.exec(mappings_query).all()

    result = []
    for mapping, technique in mappings:
        result.append(
            {
                "technique_id": technique.technique_id,
                "technique_name": technique.technique_name,
                "confidence": "medium" if mapping else "low",
            }
        )

    return result


def _get_children_aliases(db: Session, component_id: int) -> Dict[str, str]:
    children_query = select(FunctionChild).where(
        FunctionChild.parent_function_id == component_id
    )
    children = db.exec(children_query).all()

    result = {}
    for child in children:
        if child.child_alias:
            result[child.child_function_name] = child.child_alias

    return result


def get_component_summary_by_id(db: Session, component_id: int) -> Optional[Dict]:
    component_query = select(MalAPIFunction).where(MalAPIFunction.id == component_id)
    component = db.exec(component_query).first()

    if not component:
        return None

    attack_mappings = _get_attack_mappings_for_component(db, component_id)
    children_aliases = _get_children_aliases(db, component_id)

    return {
        "alias": component.alias,
        "root_function": component.root_function,
        "attack_mappings": attack_mappings,
        "children_aliases": children_aliases,
    }
