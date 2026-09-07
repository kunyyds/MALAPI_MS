"""
API 端点定义
"""

from typing import AsyncGenerator, Dict

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlmodel import Session

from app.core.database import get_db
from app.services.matrix_service import get_matrix_data, get_tactic_details
from app.services.technique_service import get_technique_details
from app.services.component_service import (
    get_component_details,
    get_components_by_hash_id,
)
from app.services.statistics_service import (
    get_technique_distribution,
    get_tactic_api_distribution,
)
from app.services.llm_service import (
    analyze_cpp_code,
    get_cached_analysis,
    save_analysis_cache,
)
from app.services.llm.client import LLMClient
# from app.services.attack_path_service import (
#     analyze_attack_path_stream,
#     get_cached_attack_path,
# )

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


@router.get("/components/{id}/analysis")
async def analyze_component_code(id: int, db: Session = Depends(get_db)):
    cached_result = get_cached_analysis(db, id)
    component_data = get_component_details(db, id)
    if not component_data:
        raise HTTPException(status_code=404, detail="Component not found")

    if cached_result:
        # 转换 cached_result 以匹配前端期望的结构
        analysis_data = cached_result["analysis"]
        formatted_analysis = {
            "summary": analysis_data.get("summary", ""),
            "purpose": analysis_data.get("summary", ""),
            "key_functions": analysis_data.get("key_functions", []),
            "security_notes": analysis_data.get("security_impact", {}).get("impact_description", ""),
            "explanation": analysis_data.get("detailed_explanation", "")
        }
        return {
            "component_id": component_data["id"],
            "hash_id": component_data["hash_id"],
            "alias": component_data["alias"],
            "analysis": formatted_analysis,
            "metadata": cached_result["metadata"],
        }

    if not component_data.get("cpp_code") or component_data["cpp_code"].strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Component has no C++ code to analyze",
        )

    component_info = {
        "id": component_data["id"],
        "hash_id": component_data["hash_id"],
        "alias": component_data["alias"],
        "summary": component_data["summary"],
        "mapped_techniques": component_data.get("mapped_techniques", []),
    }

    result = await analyze_cpp_code(component_data["cpp_code"], component_info)

    # 转换 analysis 以匹配前端期望的结构
    analysis_data = result["analysis"]
    formatted_analysis = {
        "summary": analysis_data.get("summary", ""),
        "purpose": analysis_data.get("summary", ""),
        "key_functions": analysis_data.get("key_functions", []),
        "security_notes": analysis_data.get("security_impact", {}).get("impact_description", ""),
        "explanation": analysis_data.get("detailed_explanation", "")
    }

    save_analysis_cache(
        db,
        function_id=id,
        analysis_result=result["analysis"],
        metadata=result["metadata"],
    )

    return {
        "component_id": component_data["id"],
        "hash_id": component_data["hash_id"],
        "alias": component_data["alias"],
        "analysis": formatted_analysis,
        "metadata": result["metadata"],
    }


@router.get("/components/{id}/analysis/stream")
async def analyze_component_code_stream(
    id: int, db: Session = Depends(get_db)
) -> StreamingResponse:
    """
    SSE 流式分析组件 C++ 代码

    返回 SSE 事件流：
    - type: delta, data: {text: "..."} - 内容片段
    - type: done, data: {analysis: {...}} - 完成，附带完整分析
    - type: error, data: {message: "..."} - 错误信息
    """
    from app.models.attack_models import MalAPIFunction
    from sqlmodel import select

    component_query = select(MalAPIFunction).where(MalAPIFunction.id == id)
    component = db.exec(component_query).first()

    if not component:
        raise HTTPException(status_code=404, detail="Component not found")

    if not component.cpp_code or component.cpp_code.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Component has no C++ code to analyze",
        )

    component_info = {
        "id": component.id,
        "hash_id": component.hash_id,
        "alias": component.alias,
        "summary": component.summary,
    }

    client = LLMClient()
    code = component.cpp_code or ""

    async def event_generator() -> AsyncGenerator[str, None]:
        async for event in client.analyze_cpp_code_stream(code, component_info):
            yield event
        await client.close()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/malware/{hash_value}")
async def get_components_by_hash(hash_value: str, db: Session = Depends(get_db)):
    """
    根据 hash_id 获取组件列表

    返回格式：
    {
        "hash_id": "...",
        "components": [
            {
                "id": 1,
                "hash_id": "...",
                "alias": "...",
                "root_function": "...",
                "summary": "...",
                "cpp_filepath": "...",
                "manifest_json": "...",
                "tries": 1,
                "status": "ok",
                "mapped_techniques": [
                    {
                        "technique_id": "T1190",
                        "technique_name": "Exploit Public-Facing Application"
                    }
                ]
            }
        ],
        "total_count": 1
    }
    """
    # TODO 更新参数说明
    result = get_components_by_hash_id(db, hash_value)
    return result


@router.get("/tactic/{tactic_id}")
async def get_tactic_by_id(tactic_id: str, db: Session = Depends(get_db)):
    """
    获取指定战术的详细信息及技术列表

    返回格式：
    {
        "tactic_id": "TA0001",
        "tactic_name_en": "Initial Access",
        "tactic_name_cn": "初始访问",
        "description": "...",
        "techniques": [
            {
                "id": "T1190",
                "name": "Exploit Public-Facing Application",
                "is_sub_technique": false,
                "api_count": 5,
                "sub_techniques": [
                    {
                        "id": "T1190.001",
                        "name": "...",
                        "api_count": 2
                    }
                ]
            }
        ],
        "total_technique_count": 8,
        "total_api_count": 12
    }
    """
    result = get_tactic_details(db, tactic_id)
    if not result:
        raise HTTPException(status_code=404, detail="Tactic not found")
    return result


@router.post("/attack-path/analyze")
async def analyze_attack_path(
    binary_path: str,
    hash_id: str,
    root_function: str = "main",
    db: Session = Depends(get_db),
) -> StreamingResponse:
    from sqlmodel import select
    from app.models.attack_models import MalAPIFunction

    component_query = select(MalAPIFunction).where(MalAPIFunction.hash_id == hash_id)
    components = db.exec(component_query).first()

    if not components:
        raise HTTPException(
            status_code=404,
            detail=f"No components found for hash_id: {hash_id}",
        )

    cached_result = get_cached_attack_path(db, hash_id)
    if cached_result:
        return StreamingResponse(
            iter([f"data: {cached_result['analysis']}\n\n"]),
            media_type="text/event-stream",
        )

    async def event_generator() -> AsyncGenerator[str, None]:
        async for event in analyze_attack_path_stream(
            binary_path, hash_id, root_function, db
        ):
            yield event

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/attack-path/{hash_id}")
async def get_attack_path_analysis(hash_id: str, db: Session = Depends(get_db)):
    cached_result = get_cached_attack_path(db, hash_id)
    if not cached_result:
        raise HTTPException(
            status_code=404,
            detail=f"No cached analysis found for hash_id: {hash_id}",
        )
    return cached_result


# MITRE ATT&CK 数据更新端点
@router.post("/mitre/update")
async def trigger_mitre_update(db: Session = Depends(get_db)):
    """
    手动触发 MITRE ATT&CK 数据更新
    
    返回格式：
    {
        "status": "success",
        "message": "更新完成",
        "stats": {
            "tactics_added": 0,
            "tactics_updated": 14,
            "tactics_deleted": 0,
            "techniques_added": 5,
            "techniques_updated": 200,
            "techniques_deleted": 2,
            "links_added": 10,
            "links_deleted": 5
        }
    }
    """
    from app.services.mitre.service import MitreUpdateService
    
    try:
        service = MitreUpdateService(db)
        stats = await service.run_update(use_cache=False)
        
        return {
            "status": "success",
            "message": "MITRE ATT&CK 数据更新完成",
            "stats": {
                "tactics_added": stats.tactics_added,
                "tactics_updated": stats.tactics_updated,
                "tactics_deleted": stats.tactics_deleted,
                "techniques_added": stats.techniques_added,
                "techniques_updated": stats.techniques_updated,
                "techniques_deleted": stats.techniques_deleted,
                "links_added": stats.links_added,
                "links_deleted": stats.links_deleted,
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新失败: {str(e)}")


@router.get("/mitre/update/status")
async def get_mitre_update_status(db: Session = Depends(get_db)):
    """
    获取 MITRE ATT&CK 数据更新状态
    
    返回格式：
    {
        "is_running": false,
        "last_update": "2024-01-15T10:00:00",
        "next_scheduled_update": "2024-01-22T10:00:00",
        "last_status": "success",
        "last_error": null,
        "last_update_stats": {
            "tactics_added": 0,
            "tactics_updated": 14,
            "tactics_deleted": 0,
            "techniques_added": 5,
            "techniques_updated": 200,
            "techniques_deleted": 2,
            "links_added": 10,
            "links_deleted": 5
        }
    }
    """
    from app.services.mitre.service import MitreUpdateService
    
    service = MitreUpdateService(db)
    return service.get_status()


# 统计端点
@router.get("/statistics/technique-distribution")
async def get_statistics_technique_distribution(db: Session = Depends(get_db)):
    """
    获取组件映射的技术标签分布统计

    返回格式：
    {
        "total_mappings": 1000,
        "total_techniques": 150,
        "technique_distribution": [
            {
                "technique_id": "T1055",
                "technique_name": "Process Injection",
                "mapping_count": 50,
                "description": "..."
            }
        ],
        "tactic_distribution": [
            {"tactic_name": "Defense Evasion", "count": 200},
            {"tactic_name": "Execution", "count": 150}
        ],
        "top_techniques": [
            {"technique_id": "T1055", "technique_name": "Process Injection", "mapping_count": 50}
        ]
    }
    """
    return get_technique_distribution(db)


@router.get("/statistics/tactic-api-distribution")
async def get_statistics_tactic_api_distribution(db: Session = Depends(get_db)):
    """
    获取每个战术下组件映射 API 的分布

    返回格式：
    [
        {
            "tactic_id": "TA0001",
            "tactic_name_en": "Initial Access",
            "tactic_name_cn": "初始访问",
            "api_count": 50,
            "technique_count": 10
        }
    ]
    """
    return get_tactic_api_distribution(db)
