"""
统一 LLM 客户端

提供高级 API，封装 Provider 的使用
"""

from datetime import datetime, timezone
from typing import Any, AsyncGenerator, Dict, List, Optional

from app.services.llm.base_provider import BaseLLMProvider
from app.services.llm.provider_factory import LLMProviderFactory
from app.services.prompts.cpp_analysis import (
    build_cpp_analysis_prompt,
    parse_cpp_analysis_response,
)


class LLMClient:
    def __init__(self, provider: Optional[str] = None):
        self._provider: Optional[BaseLLMProvider] = None
        self._provider_name = provider

    @property
    def provider(self) -> BaseLLMProvider:
        if self._provider is None:
            self._provider = LLMProviderFactory.create(self._provider_name)
        return self._provider

    async def analyze_cpp_code(
        self, code: str, component_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        messages = build_cpp_analysis_prompt(code, component_info)
        response = await self.provider.chat(messages, temperature=0.3)

        try:
            analysis = parse_cpp_analysis_response(response.content)
        except Exception as e:
            raise Exception(f"解析分析结果失败: {e}")

        return {
            "component_id": component_info.get("id"),
            "hash_id": component_info.get("hash_id"),
            "alias": component_info.get("alias"),
            "analysis": analysis,
            "metadata": {
                "model": response.model,
                "tokens_used": response.tokens_used,
                "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
            },
        }

    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> str:
        kwargs: Dict[str, Any] = {"temperature": temperature}
        if max_tokens:
            kwargs["max_tokens"] = max_tokens

        response = await self.provider.chat(messages, **kwargs)
        return response.content

    async def stream_chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ):
        kwargs: Dict[str, Any] = {"temperature": temperature}
        if max_tokens:
            kwargs["max_tokens"] = max_tokens

        return self.provider.stream_chat(messages, **kwargs)

    async def analyze_cpp_code_stream(
        self,
        code: str,
        component_info: Dict[str, Any],
    ) -> AsyncGenerator[str, None]:
        messages = build_cpp_analysis_prompt(code, component_info)
        full_content = ""
        try:
            async for chunk in self.provider.stream_chat(messages, temperature=0.3):
                delta = chunk.get("delta", "")
                if delta:
                    full_content += delta
                    yield f"data: {self._sse_event('delta', {'text': delta})}\n\n"

            analysis = parse_cpp_analysis_response(full_content)
            yield f"data: {self._sse_event('done', {'analysis': analysis})}\n\n"

        except Exception as e:
            yield f"data: {self._sse_event('error', {'message': str(e)})}\n\n"

    def _sse_event(self, event_type: str, data: Dict[str, Any]) -> str:
        import json

        return json.dumps({"type": event_type, "data": data})

    async def close(self) -> None:
        if self._provider is not None and hasattr(self._provider, "close"):
            await self._provider.close()
