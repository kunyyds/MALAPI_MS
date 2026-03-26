import json
from datetime import datetime, timedelta
from typing import Any, Dict, AsyncGenerator, Optional
from sqlmodel import Session, select

from app.models.attack_models import AttackPathAnalysisCache
from app.services.attack_path.callgraph_service import build_callgraph
from app.services.attack_path.component_summary_service import (
    get_components_summary_from_db,
)
from app.services.llm.client import LLMClient
from app.services.prompts.attack_path_analysis import (
    build_attack_path_prompt,
    parse_attack_path_response,
)


def get_cached_attack_path(db: Session, hash_id: str) -> Optional[Dict]:
    cache_query = select(AttackPathAnalysisCache).where(
        AttackPathAnalysisCache.hash_id == hash_id
    )
    cached = db.exec(cache_query).first()

    if not cached:
        return None

    if cached.expires_at and cached.expires_at <= datetime.now():
        return None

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


def save_attack_path_cache(
    db: Session,
    hash_id: str,
    binary_path: str,
    root_function: str,
    callgraph_data: Dict,
    components_summary: list,
    analysis_result: Dict,
    metadata: Dict,
    expires_in_days: int = 7,
) -> AttackPathAnalysisCache:
    existing_query = select(AttackPathAnalysisCache).where(
        AttackPathAnalysisCache.hash_id == hash_id
    )
    existing = db.exec(existing_query).first()

    if existing:
        existing.binary_path = binary_path
        existing.root_function = root_function
        existing.callgraph_data = json.dumps(callgraph_data)
        existing.components_summary = json.dumps(components_summary)
        existing.analysis_result = json.dumps(analysis_result)
        existing.llm_model = metadata.get("model")
        existing.token_usage = metadata.get("tokens_used")
        existing.expires_at = datetime.now() + timedelta(days=expires_in_days)
        existing.created_at = datetime.now()
        db.add(existing)
        db.commit()
        db.refresh(existing)
        return existing

    new_cache = AttackPathAnalysisCache(
        hash_id=hash_id,
        binary_path=binary_path,
        root_function=root_function,
        callgraph_data=json.dumps(callgraph_data),
        components_summary=json.dumps(components_summary),
        analysis_result=json.dumps(analysis_result),
        llm_model=metadata.get("model"),
        token_usage=metadata.get("tokens_used"),
        expires_at=datetime.now() + timedelta(days=expires_in_days),
    )
    db.add(new_cache)
    db.commit()
    db.refresh(new_cache)
    return new_cache


async def analyze_attack_path_stream(
    binary_path: str,
    hash_id: str,
    root_function: str,
    db: Session,
) -> AsyncGenerator[str, None]:
    client = LLMClient()

    yield _sse_event("status", {"message": "Building call graph from binary..."})

    callgraph_data = build_callgraph(binary_path, root_function)

    yield _sse_event("callgraph", {"callgraph": callgraph_data})
    yield _sse_event("status", {"message": "Call graph built successfully"})

    yield _sse_event("status", {"message": "Retrieving component information..."})

    components_summary = get_components_summary_from_db(db, hash_id)

    yield _sse_event("components", {"components": components_summary})
    yield _sse_event(
        "status", {"message": f"Found {len(components_summary)} components"}
    )

    yield _sse_event("status", {"message": "Analyzing attack path with LLM..."})

    messages = build_attack_path_prompt(callgraph_data, components_summary, hash_id)

    full_content = ""
    try:
        async for chunk in client.provider.stream_chat(messages, temperature=0.3):
            delta = chunk.get("delta", "")
            if delta:
                full_content += delta
                yield _sse_event("delta", {"text": delta})

        analysis = parse_attack_path_response(full_content)

        metadata = {
            "model": (
                client.provider.model
                if hasattr(client.provider, "model")
                else "unknown"
            ),
            "tokens_used": len(full_content) // 4,
        }

        save_attack_path_cache(
            db,
            hash_id,
            binary_path,
            root_function,
            callgraph_data,
            components_summary,
            analysis,
            metadata,
        )

        yield _sse_event("done", {"analysis": analysis})

    except Exception as e:
        yield _sse_event("error", {"message": str(e)})
    finally:
        await client.close()


def _sse_event(event_type: str, data: Dict[str, Any]) -> str:
    return json.dumps({"type": event_type, "data": data})
