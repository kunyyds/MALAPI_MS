"""
数据库管理模块
提供数据库引擎、会话管理和初始化功能
"""
import logging
from contextlib import contextmanager
from typing import Generator

from sqlmodel import Session, SQLModel, create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings

logger = logging.getLogger(__name__)

# 全局单例 - 数据库引擎
_engine = None

def get_engine():
    """获取全局唯一的数据库引擎"""
    global _engine
    if _engine is None:
        settings = get_settings()
        connect_args = {}

        # SQLite 专用配置
        if settings.database.db_type.lower() == "sqlite":
            connect_args["check_same_thread"] = False
        zone = 1
        # 版本1
        if zone == 1:
            _engine = create_engine(
                    settings.database.database_url,
                    echo=settings.database.db_echo,
                    pool_size=settings.database.db_pool_size,
                    max_overflow=settings.database.db_max_overflow,
                    pool_timeout=settings.database.db_pool_timeout,
                    pool_recycle=settings.database.db_pool_recycle,
                    pool_pre_ping=True,  # 连接前测试连接有效性
                    connect_args=connect_args,
            )
        # 版本2
        else:
            _engine = create_engine(
                settings.database.database_url,
                echo=settings.database.db_echo,
                connect_args=connect_args,
                pool_pre_ping=True,  # 自动检查连接有效性
                # 非 SQLite 数据库启用连接池
                pool_size=settings.database.db_pool_size if settings.database.db_type != "sqlite" else None,
                max_overflow=settings.database.db_max_overflow if settings.database.db_type != "sqlite" else None,
                pool_timeout=settings.database.db_pool_timeout if settings.database.db_type != "sqlite" else None,
                pool_recycle=settings.database.db_pool_recycle if settings.database.db_type != "sqlite" else None,
            )
        logger.info(f"数据库引擎初始化完成: {settings.database.database_url}")
    return _engine

@contextmanager
def get_session() -> Generator[Session, None, None]:
    """
    标准数据库会话上下文管理器
    自动提交/回滚/关闭
    """
    engine = get_engine()
    session = Session(
        engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False
    )
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"数据库会话异常: {str(e)}", exc_info=True)
        raise
    finally:
        session.close()

def get_db() -> Generator[Session, None, None]:
    """
    ✅ FastAPI 依赖注入专用
    """
    with get_session() as session:
        yield session

def create_tables() -> None:
    """创建所有数据表"""
    # 导入所有模型确保注册
    from app.models import attack_models
    
    engine = get_engine()
    SQLModel.metadata.create_all(engine)
    logger.info("所有数据库表创建完成")

def drop_tables() -> None:
    """删除所有数据表（危险操作）"""
    from app.models import attack_models
    
    engine = get_engine()
    SQLModel.metadata.drop_all(engine)
    logger.warning("所有数据库表已删除！")

def close_engine() -> None:
    """关闭数据库引擎，释放连接池"""
    global _engine
    if _engine:
        _engine.dispose()
        _engine = None
        logger.info("数据库连接池已关闭")

# 对外导出的初始化函数
def init_db():
    create_tables()

def reset_db():
    drop_tables()
    create_tables()
