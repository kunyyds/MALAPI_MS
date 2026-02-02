"""
应用配置管理模块
提供数据库和应用配置，支持环境变量覆盖
"""

from functools import lru_cache
from typing import Optional
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """
    数据库配置类

    支持通过环境变量配置不同类型的数据库：
    - SQLite: DB_TYPE=sqlite, DB_SQLITE_PATH=malapi.db
    - PostgreSQL: DB_TYPE=postgresql, DB_POSTGRES_*
    - MySQL: DB_TYPE=mysql, DB_MYSQL_*
    """

    # 数据库类型 (sqlite, postgresql, mysql)
    db_type: str = Field(
        default="sqlite", description="数据库类型: sqlite, postgresql, mysql"
    )

    # SQLite 配置
    sqlite_path: str = Field(default="malapi.db", description="SQLite 数据库文件路径")

    # PostgreSQL 配置
    postgres_host: str = Field(default="localhost", description="PostgreSQL 主机地址")
    postgres_port: int = Field(default=5432, description="PostgreSQL 端口")
    postgres_user: Optional[str] = Field(default=None, description="PostgreSQL 用户名")
    postgres_password: Optional[SecretStr] = Field(
        default=None, description="PostgreSQL 密码"
    )
    postgres_dbname: str = Field(default="malapi", description="PostgreSQL 数据库名")

    # MySQL 配置
    mysql_host: str = Field(default="localhost", description="MySQL 主机地址")
    mysql_port: int = Field(default=3306, description="MySQL 端口")
    mysql_user: Optional[str] = Field(default=None, description="MySQL 用户名")
    mysql_password: Optional[SecretStr] = Field(default=None, description="MySQL 密码")
    mysql_dbname: str = Field(default="malapi", description="MySQL 数据库名")

    # 通用数据库配置
    db_echo: bool = Field(default=False, description="是否输出 SQL 语句（开发模式）")
    db_pool_size: int = Field(default=5, description="数据库连接池大小")
    db_max_overflow: int = Field(default=10, description="连接池最大溢出数")
    db_pool_timeout: int = Field(default=30, description="连接池获取连接超时时间（秒）")
    db_pool_recycle: int = Field(default=3600, description="连接池回收时间（秒）")

    @property
    def database_url(self) -> str:
        """
        根据配置构建数据库连接 URL

        Returns:
            数据库连接字符串
        """
        db_type = self.db_type.lower()

        if db_type == "sqlite":
            # SQLite URL 格式: sqlite:///path/to/db.db
            return f"sqlite:///{self.sqlite_path}"

        elif db_type == "postgresql":
            # PostgreSQL URL 格式: postgresql://user:password@host:port/dbname
            user = self.postgres_user or ""
            password = (
                self.postgres_password.get_secret_value()
                if self.postgres_password
                else ""
            )
            if user and password:
                return f"postgresql://{user}:{password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_dbname}"
            else:
                return f"postgresql://{self.postgres_host}:{self.postgres_port}/{self.postgres_dbname}"

        elif db_type == "mysql":
            # MySQL URL 格式: mysql+pymysql://user:password@host:port/dbname
            user = self.mysql_user or ""
            password = (
                self.mysql_password.get_secret_value() if self.mysql_password else ""
            )
            if user and password:
                return f"mysql+pymysql://{user}:{password}@{self.mysql_host}:{self.mysql_port}/{self.mysql_dbname}"
            else:
                return f"mysql+pymysql://{self.mysql_host}:{self.mysql_port}/{self.mysql_dbname}"

        else:
            raise ValueError(f"不支持的数据库类型: {self.db_type}")

    @property
    def async_database_url(self) -> str:
        """
        根据配置构建异步数据库连接 URL

        Returns:
            异步数据库连接字符串
        """
        url = self.database_url

        # 将同步 URL 转换为异步 URL
        if url.startswith("sqlite:///"):
            return url.replace("sqlite:///", "sqlite+aiosqlite:///", 1)
        elif url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+asyncpg://", 1)
        elif url.startswith("mysql+pymysql://"):
            return url.replace("mysql+pymysql://", "mysql+aiomysql://", 1)
        else:
            return url

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="DB_",  # 环境变量前缀
        case_sensitive=False,
        extra="ignore",
    )


class Settings(BaseSettings):
    """
    应用总配置类

    包含应用基础配置和数据库配置
    """

    # 应用基础配置
    app_name: str = Field(default="MalAPI_MS", description="应用名称")
    app_version: str = Field(default="0.1.0", description="应用版本")
    debug: bool = Field(default=False, description="调试模式")

    # 数据库配置
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)

    # API 配置
    api_prefix: str = Field(default="/api/v1", description="API 路径前缀")
    docs_enabled: bool = Field(default=True, description="是否启用文档")

    # 其他配置（可扩展）
    cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        description="CORS 允许的源",
    )

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )


@lru_cache()
def get_settings() -> Settings:
    """
    获取单例配置对象

    使用 lru_cache 确保配置只加载一次

    Returns:
        Settings 实例
    """
    return Settings()
