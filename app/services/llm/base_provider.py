"""
LLM Provider 抽象基类

定义所有 LLM Provider 必须实现的接口
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, AsyncIterator, Dict, List, Optional


@dataclass
class LLMResponse:
    content: str
    model: str
    tokens_used: int
    finish_reason: str
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat() + "Z"
    )


@dataclass
class LLMConfig:
    api_key: Optional[str] = None
    model: str = "deepseek-chat"
    base_url: Optional[str] = None
    timeout: int = 120
    max_concurrency: int = 10


class BaseLLMProvider(ABC):
    def __init__(self, config: Dict[str, Any]):
        self.api_key = config.get("api_key")
        self.model = config.get("model", "deepseek-chat")
        self.base_url = config.get("base_url")
        self.timeout = config.get("timeout", 120)
        self.max_concurrency = config.get("max_concurrency", 10)

    @abstractmethod
    async def chat(self, messages: List[Dict[str, str]], **kwargs: Any) -> LLMResponse:
        """
        发送聊天请求

        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            **kwargs: 可选参数 (temperature, max_tokens, stream 等)

        Returns:
            LLMResponse: 包含响应内容、元数据的对象
        """
        ...

    @abstractmethod
    async def stream_chat(
        self, messages: List[Dict[str, str]], **kwargs: Any
    ) -> AsyncIterator[Dict[str, Any]]:
        yield {}

    def is_configured(self) -> bool:
        return bool(self.api_key and self.model)

    async def close(self) -> None:
        pass

    @staticmethod
    def parse_json_response(content: str) -> Dict[str, Any]:
        """解析 JSON 响应，支持处理 markdown 代码块"""
        import json

        content = content.strip()
        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        return json.loads(content.strip())
