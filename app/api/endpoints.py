"""
API 端点定义
"""

from typing import Dict

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app.core.database import get_db
from app.services.matrix_service import get_matrix_data
from app.services.technique_service import get_technique_details
from app.services.component_service import get_component_details

router = APIRouter()


@router.get("/matrix", response_model=Dict[str, dict])
async def get_tactics_techniques_matrix(db: Session = Depends(get_db)):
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
    """
    return get_matrix_data(db)


@router.get("/techniques/{tech_id}")
async def get_technique_by_id(tech_id: str, db: Session = Depends(get_db)):
    """
    获取指定技术的详细信息及映射组件列表

    返回格式：
    {
        "technique_id": "T1190",
        "technique_name": "Exploit Public-Facing Application",
        "is_sub_technique": false,
        "parent_technique_id": null,
        "description": "...",
        "mitre_description": "...",
        "mitre_url": "...",
        "mitre_detection": "...",
        "mitre_mitigation": "...",
        "stix_id": "...",
        "platforms": "...",
        "tactics": [
            {"tactic_id": "TA0001", "tactic_name_en": "Initial Access"}
        ],
        "mapped_components": [
            {
                "id": 1,
                "hash_id": "...",
                "alias": "...",
                "summary": "...",
                "source_technique_id": "T1190"
            }
        ],
        "total_component_count": 10,
        "sub_techniques_summary": [
            {
                "technique_id": "T1190.001",
                "technique_name": "...",
                "component_count": 5
            }
        ]
    }

    注意：
    - 如果是父技术，mapped_components 包含自身组件 + 所有子技术组件
    - source_technique_id 标识每个组件来自哪个技术
    - sub_techniques_summary 仅父技术包含
    """
    result = get_technique_details(db, tech_id)
    if not result:
        raise HTTPException(status_code=404, detail="Technique not found")
    return result


@router.get("/components/{id}")
async def get_component_by_id(id: int, db: Session = Depends(get_db)):
    """
    获取指定组件的详细信息及映射技术列表

    返回格式：
    {
        "id": 1,
        "hash_id": "...",
        "alias": "...",
        "root_function": "...",
        "summary": "...",
        "cpp_code": "...",
        "cpp_filepath": "...",
        "manifest_json": "...",
        "tries": 1,
        "status": "ok",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00",
        "mapped_techniques": [
            {
                "technique_id": "T1190",
                "technique_name": "Exploit Public-Facing Application"
            }
        ]
    }
    """
    result = get_component_details(db, id)
    if not result:
        raise HTTPException(status_code=404, detail="Component not found")
    return result
