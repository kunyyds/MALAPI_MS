"""
DeepSeek Provider 实现
"""

import asyncio
import json
from typing import Any, AsyncIterator, Dict, List, Optional

import aiohttp

from app.services.llm.base_provider import BaseLLMProvider, LLMResponse


class DeepSeekProvider(BaseLLMProvider):
    BASE_URL = "https://api.deepseek.com/v1/chat/completions"

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self._session: Optional[aiohttp.ClientSession] = None
        self._semaphore: Optional[asyncio.Semaphore] = None
        self._key_index = 0
        self._keys: List[str] = []
        self._lock: Optional[asyncio.Lock] = None

        if self.api_key:
            if isinstance(self.api_key, list):
                self._keys = self.api_key
            else:
                self._keys = [self.api_key]

    def _init_session(self) -> None:
        if self._semaphore is None:
            self._semaphore = asyncio.Semaphore(self.max_concurrency)
        if self._lock is None:
            self._lock = asyncio.Lock()

    async def _get_session(self) -> aiohttp.ClientSession:
        self._init_session()
        if self._session is None or self._session.closed:
            connector = aiohttp.TCPConnector(
                limit=100,
                limit_per_host=20,
                enable_cleanup_closed=True,
            )
            self._session = aiohttp.ClientSession(
                connector=connector,
                timeout=aiohttp.ClientTimeout(total=self.timeout),
                headers={"Content-Type": "application/json"},
            )
        return self._session

    async def _get_next_key(self) -> str:
        if not self._keys:
            raise ValueError("No API keys available")
        async with self._lock:  # type: ignore
            key = self._keys[self._key_index]
            self._key_index = (self._key_index + 1) % len(self._keys)
            return key

    async def chat(self, messages: List[Dict[str, str]], **kwargs: Any) -> LLMResponse:
        self._init_session()
        retry_count = kwargs.pop("retry_count", 3)

        async with self._semaphore:  # type: ignore
            for attempt in range(retry_count):
                try:
                    session = await self._get_session()
                    api_key = await self._get_next_key()

                    payload: Dict[str, Any] = {
                        "model": self.model,
                        "messages": messages,
                    }

                    if "temperature" in kwargs:
                        payload["temperature"] = kwargs["temperature"]
                    if "max_tokens" in kwargs:
                        payload["max_tokens"] = kwargs["max_tokens"]
                    if "stream" in kwargs:
                        payload["stream"] = kwargs["stream"]

                    async with session.post(
                        self.BASE_URL,
                        headers={"Authorization": f"Bearer {api_key}"},
                        json=payload,
                    ) as response:
                        if response.status == 429 and attempt < retry_count - 1:
                            await asyncio.sleep(2**attempt)
                            continue
                        response.raise_for_status()
                        result = await response.json()

                        return LLMResponse(
                            content=result["choices"][0]["message"]["content"],
                            model=result.get("model", self.model),
                            tokens_used=result.get("usage", {}).get("total_tokens", 0),
                            finish_reason=result["choices"][0].get(
                                "finish_reason", "stop"
                            ),
                        )

                except aiohttp.ClientError as e:
                    if attempt < retry_count - 1:
                        await asyncio.sleep(2**attempt)
                        continue
                    raise Exception(f"DeepSeek API 请求错误: {str(e)}")
                except Exception as e:
                    raise Exception(f"DeepSeek API 异常: {str(e)}")

        raise Exception("达到最大重试次数")

    async def stream_chat(
        self, messages: List[Dict[str, str]], **kwargs: Any
    ) -> AsyncIterator[Dict[str, Any]]:
        self._init_session()
        session = await self._get_session()
        api_key = await self._get_next_key()

        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "stream": True,
        }

        if "temperature" in kwargs:
            payload["temperature"] = kwargs["temperature"]
        if "max_tokens" in kwargs:
            payload["max_tokens"] = kwargs["max_tokens"]

        async with session.post(
            self.BASE_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json=payload,
        ) as response:
            response.raise_for_status()

            async for line in response.content:
                line = line.decode("utf-8").strip()
                if not line or line == "data: [DONE]":
                    continue

                if line.startswith("data: "):
                    line = line[6:]

                try:
                    chunk = json.loads(line)
                    delta = (
                        chunk.get("choices", [{}])[0]
                        .get("delta", {})
                        .get("content", "")
                    )
                    finish = chunk.get("choices", [{}])[0].get("finish_reason")

                    yield {
                        "delta": delta,
                        "finish_reason": finish,
                        "usage": chunk.get("usage", {}),
                    }

                    if finish:
                        break
                except json.JSONDecodeError:
                    continue

    async def close(self) -> None:
        if self._session and not self._session.closed:
            await self._session.close()
