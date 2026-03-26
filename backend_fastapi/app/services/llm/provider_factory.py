"""
LLM Provider 工厂类

负责创建和管理 LLM Provider 实例
"""

from typing import Any, Dict, List, Optional, Type

from app.services.llm.base_provider import BaseLLMProvider
from app.services.llm.config import LLMConfig, get_llm_config
from app.services.llm.deepseek_provider import DeepSeekProvider


class LLMProviderFactory:
    PROVIDERS: Dict[str, Type[BaseLLMProvider]] = {
        "deepseek": DeepSeekProvider,
    }

    @classmethod
    def create(cls, provider: Optional[str] = None) -> BaseLLMProvider:
        config = get_llm_config()
        provider_name = (provider or config.provider).lower().strip()

        if provider_name not in cls.PROVIDERS:
            available = ", ".join(cls.PROVIDERS.keys())
            raise ValueError(
                f"Unknown provider: {provider_name}. Available: {available}"
            )

        provider_config = cls._build_provider_config(provider_name, config)
        return cls.PROVIDERS[provider_name](provider_config)

    @classmethod
    def _build_provider_config(cls, provider: str, config: LLMConfig) -> Dict[str, Any]:
        base_config = {
            "timeout": config.timeout,
            "max_concurrency": config.max_concurrency,
        }

        if provider == "deepseek":
            return {
                **base_config,
                "api_key": config.deepseek_api_key,
                "model": config.deepseek_model,
                "base_url": config.deepseek_base_url,
            }

        return base_config

    @classmethod
    def get_available_providers(cls) -> List[str]:
        available = []
        for name, provider_cls in cls.PROVIDERS.items():
            try:
                test_config = cls._build_provider_config(name, get_llm_config())
                provider = provider_cls(test_config)
                if provider.is_configured():
                    available.append(name)
            except Exception:
                continue
        return available

    @classmethod
    def get_provider_info(cls, provider: str) -> Dict[str, Any]:
        normalized = provider.lower().strip()
        if normalized not in cls.PROVIDERS:
            raise ValueError(f"Unknown provider: {provider}")

        config = get_llm_config()
        provider_config = cls._build_provider_config(normalized, config)
        provider_instance = cls.PROVIDERS[normalized](provider_config)

        return {
            "name": normalized,
            "configured": provider_instance.is_configured(),
            "model": provider_config.get("model", "unknown"),
            "supports_streaming": True,
        }
