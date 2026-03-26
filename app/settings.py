"""
应用设置模块 - 配置统一入口点

提供配置的便捷访问方式，简化配置导入
"""

from app.core.config import DatabaseSettings, Settings, get_settings

# 导出单例配置对象
settings = get_settings()

# 便捷访问常用配置项
app_name = settings.app_name
app_version = settings.app_version
debug = settings.debug

# 数据库配置
database_url = settings.database.database_url
db_type = settings.database.db_type

# API 配置
api_prefix = settings.api_prefix
docs_enabled = settings.docs_enabled

# 导出类供外部使用
__all__ = [
    "settings",
    "get_settings",
    "Settings",
    "DatabaseSettings",
    # 常用配置项
    "app_name",
    "app_version",
    "debug",
    "database_url",
    "db_type",
    "api_prefix",
    "docs_enabled",
]
