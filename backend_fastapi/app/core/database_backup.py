"""
数据库管理模块
提供数据库引擎、会话管理和初始化功能
"""

import logging
from contextlib import asynccontextmanager, contextmanager
from typing import AsyncGenerator, Generator

from sqlmodel import Session, SQLModel, create_engine

from app.models import model_component, model_mitre

# from sqlalchemy.orm import sessionmaker

from .config import get_settings

logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    数据库管理类 - 单例模式

    管理数据库引擎、会话工厂和数据库初始化
    """

    _instance = None
    _engine = None
    _session_factory = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @property
    def engine(self):
        """
        获取数据库引擎

        Returns:
            SQLAlchemy 引擎实例
        """
        if self._engine is None:
            settings = get_settings()
            connect_args = {}

            # SQLite 特殊配置
            if settings.database.db_type.lower() == "sqlite":
                connect_args["check_same_thread"] = False

            self._engine = create_engine(
                settings.database.database_url,
                echo=settings.database.db_echo,
                pool_size=settings.database.db_pool_size,
                max_overflow=settings.database.db_max_overflow,
                pool_timeout=settings.database.db_pool_timeout,
                pool_recycle=settings.database.db_pool_recycle,
                pool_pre_ping=True,  # 连接前测试连接有效性
                connect_args=connect_args,
            )
            logger.info(f"数据库引擎已创建: {settings.database.database_url}")
        return self._engine

    @property
    def session_factory(self):
        """
        获取数据库会话工厂

        Returns:
            SQLAlchemy 会话工厂
        """
        if self._session_factory is None:
            self._session_factory = Session(
                bind=self.engine,
                autocommit=False,
                autoflush=False,
                expire_on_commit=False,
            )
        return self._session_factory

    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        """
        获取数据库会话的上下文管理器

        自动处理事务提交和回滚

        Yields:
            数据库会话
        """
        session = self.session_factory
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"数据库会话错误 in get_session: {e}")
            raise
        finally:
            session.close()

    def create_tables(self):
        """
        创建所有数据库表

        基于 SQLModel 中定义的模型创建表结构
        """
        # 导入所有模型以确保它们被注册到 metadata
        from app.models import model_llm

        SQLModel.metadata.create_all(self.engine)
        logger.info("数据库表已创建")

    def drop_tables(self):
        """
        删除所有数据库表

        警告：此操作会删除所有数据！
        """
        # 导入所有模型
        from app.models import model_llm

        SQLModel.metadata.drop_all(self.engine)
        logger.info("数据库表已删除")

    def close(self):
        """
        关闭数据库连接

        释放所有数据库资源
        """
        if self._engine:
            self._engine.dispose()
            logger.info("数据库连接已关闭")


# 全局数据库管理器实例
db_manager = DatabaseManager()


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI 依赖注入 - 获取数据库会话

    在 FastAPI 路由中使用此函数获取数据库会话

    Example:
        @app.get("/items")
        def read_items(db: Session = Depends(get_db)):
            items = db.exec(select(Item)).all()
            return items

    Yields:
        数据库会话
    """
    session = db_manager.session_factory
    try:
        yield session
        # session.commit()
    except Exception as e:
        # session.rollback()
        logger.error(f"数据库会话错误 in get_db: {e}")
        raise
    finally:
        # session.close()
        pass


def init_db():
    """
    初始化数据库

    创建所有表结构。通常在应用启动时调用。
    """
    db_manager.create_tables()


def reset_db():
    """
    重置数据库

    删除所有表并重新创建。警告：此操作会删除所有数据！
    """
    db_manager.drop_tables()
    db_manager.create_tables()
