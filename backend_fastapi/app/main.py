"""
FastAPI 应用主入口

恶意软件组件管理系统 API 服务
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.core.database import db_manager, init_db
from app.settings import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理

    启动时初始化数据库，关闭时清理资源
    """
    # 启动时初始化数据库
    init_db()
    yield
    # 关闭时清理资源
    db_manager.close()


# 创建 FastAPI 应用实例
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="恶意软件组件管理系统 API",
    lifespan=lifespan,
    docs_url="/docs" if settings.docs_enabled else None,
    redoc_url="/redoc" if settings.docs_enabled else None,
)

# 添加 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """
    根路径

    返回应用基本信息
    """
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "database": settings.database.db_type,
        "database_url": settings.database.database_url,
        "debug": settings.debug,
    }


@app.get("/health")
async def health():
    """
    健康检查端点

    返回服务健康状态
    """
    return {
        "status": "healthy",
        "database": settings.database.db_type,
    }


# 注册 API 路由
from app.api.endpoints import router

app.include_router(router, prefix=settings.api_prefix)


# 当直接运行此模块时启动服务器
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # 开发模式启用热重载
        reload_dirs=["app"],
    )
