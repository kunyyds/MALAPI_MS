"""
LLM 配置模块

提供 LLM Provider 的配置管理，支持环境变量覆盖
"""

from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings


class LLMConfig(BaseSettings):
    provider: str = "deepseek"
    deepseek_api_key: Optional[str] = None
    deepseek_model: str = "deepseek-chat"
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    max_concurrency: int = 10
    timeout: int = 120

    model_config = {
        "env_prefix": "LLM_",
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache()
def get_llm_config() -> LLMConfig:
    return LLMConfig()
