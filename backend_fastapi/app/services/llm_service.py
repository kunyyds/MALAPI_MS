from typing import Any, Dict, Optional
from datetime import datetime, timedelta
import json

from sqlmodel import Session, select

from app.models.attack_models import LLManalysisCache
from app.services.llm.client import LLMClient


async def analyze_cpp_code(code: str, component_info: Dict[str, Any]) -> Dict[str, Any]:
    client = LLMClient()
    try:
        return await client.analyze_cpp_code(code, component_info)
    finally:
        await client.close()


def get_cached_analysis(
    db: Session, function_id: int, analysis_type: str = "cpp_analysis"
) -> Optional[Dict[str, Any]]:
    """
    查询 LLM 分析缓存

    Args:
        db: 数据库会话
        function_id: 组件 ID
        analysis_type: 分析类型，默认为 "cpp_analysis"

    Returns:
        缓存结果字典，如果无缓存或已过期返回 None
    """
    import logging
    logger = logging.getLogger(__name__)

    cache_query = select(LLManalysisCache).where(
        LLManalysisCache.function_id == function_id,
        LLManalysisCache.analysis_type == analysis_type,
    )
    cached = db.exec(cache_query).first()

    if not cached:
        logger.info(f"Cache miss for function_id={function_id}, analysis_type={analysis_type}")
        return None

    if cached.expires_at and cached.expires_at <= datetime.now():
        logger.info(f"Cache expired for function_id={function_id}, expires_at={cached.expires_at}, now={datetime.now()}")
        return None

    logger.info(f"Cache hit for function_id={function_id}")
    return {
        "analysis": (
            json.loads(cached.analysis_result) if cached.analysis_result else None
        ),
        "metadata": {
            "model": cached.llm_model,
            "tokens_used": cached.token_usage,
            "timestamp": (
                cached.created_at.isoformat() + "Z" if cached.created_at else None
            ),
            "cached": True,
        },
    }


def save_analysis_cache(
    db: Session,
    function_id: int,
    analysis_result: Dict[str, Any],
    metadata: Dict[str, Any],
    analysis_type: str = "cpp_analysis",
    expires_in_days: int = 7,
) -> LLManalysisCache:
    """
    保存 LLM 分析结果到缓存

    Args:
        db: 数据库会话
        function_id: 组件 ID
        analysis_result: 分析结果
        metadata: 元数据（包含 model, tokens_used 等）
        analysis_type: 分析类型，默认为 "cpp_analysis"
        expires_in_days: 缓存过期天数，默认为 7 天

    Returns:
        创建的缓存记录
    """
    existing_query = select(LLManalysisCache).where(
        LLManalysisCache.function_id == function_id,
        LLManalysisCache.analysis_type == analysis_type,
    )
    existing = db.exec(existing_query).first()

    if existing:
        existing.llm_model = metadata.get("model")
        existing.analysis_result = json.dumps(analysis_result)
        existing.token_usage = metadata.get("tokens_used")
        existing.expires_at = datetime.now() + timedelta(days=expires_in_days)
        existing.created_at = datetime.now()
        db.add(existing)
        db.commit()
        db.refresh(existing)
        return existing

    new_cache = LLManalysisCache(
        function_id=function_id,
        analysis_type=analysis_type,
        llm_model=metadata.get("model"),
        analysis_result=json.dumps(analysis_result),
        token_usage=metadata.get("tokens_used"),
        expires_at=datetime.now() + timedelta(days=expires_in_days),
    )
    db.add(new_cache)
    db.commit()
    db.refresh(new_cache)
    return new_cache
