"""
MITRE ATT&CK 更新服务配置
"""

from typing import Optional
from pydantic_settings import BaseSettings


class MitreConfig(BaseSettings):
    """
    MITRE ATT&CK 数据更新配置
    """
    # STIX 数据下载地址
    mitre_stix_url: str = "https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack.json"
    
    # 更新频率（小时）
    update_interval_hours: int = 168  # 每周一次（168小时）
    
    # 本地缓存目录
    cache_dir: str = "data/mitre"
    
    # 超时时间（秒）
    download_timeout: int = 60
    
    # 是否启用定时更新
    enable_scheduled_update: bool = True
    
    # 更新时间（小时，0-23）
    scheduled_update_hour: int = 2
    
    # 更新日志保留天数
    log_retention_days: int = 30

    model_config = {
        "env_prefix": "MITRE_",
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }
