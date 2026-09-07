# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

MalAPI_MS 是一个前后端分离的恶意软件 API 组件管理系统，专注于恶意软件 API 函数与 MITRE ATT&CK 框架的关联分析。

**项目结构说明：**
- 项目根目录：`/home/mine/workspace/MalAPI_MS/`
- 后端目录：`backend_fastapi/`（所有后端开发在此目录执行）
- 前端目录：`frontend/`（所有前端开发在此目录执行）

## 技术栈

### 后端
- **语言**: Python 3.13+
- **Web 框架**: FastAPI >= 0.128.0
- **ORM**: SQLModel >= 0.0.31 (基于 SQLAlchemy 2.0)
- **数据库**: SQLite (支持 PostgreSQL/MySQL)
- **包管理器**: uv
- **服务器**: Uvicorn
- **测试框架**: pytest

### 前端
- **语言**: TypeScript
- **框架**: Vue 3.5+
- **构建工具**: Vite 7.2+
- **UI 库**: Element Plus 2.13+
- **路由**: Vue Router 5.0+
- **状态管理**: Pinia 3.0+
- **HTTP 客户端**: Axios
- **代码高亮**: highlight.js

## 开发环境设置

### 后端设置

```bash
# 进入后端项目目录
cd backend_fastapi

# 安装依赖 (使用 uv)
uv sync

# 激活虚拟环境
source .venv/bin/activate  # Linux/macOS
# 或
.venv\Scripts\activate  # Windows
```

### 前端设置

```bash
# 进入前端项目目录
cd frontend

# 安装依赖 (使用 npm)
npm install
```

## 常用命令

### 后端命令

```bash
# 进入后端目录
cd backend_fastapi

# 启动 FastAPI 服务器 (默认端口 8000)
uv run -m app.main

# 或使用 uvicorn 直接运行
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 创建数据库表
python -c "from app.core.database import db_manager; db_manager.create_tables()"

# 重置数据库（删除并重新创建所有表，危险操作！）
python -c "from app.core.database import reset_db; reset_db()"

# 运行所有测试
pytest

# 运行特定测试文件（详细输出）
pytest test/test_technique_endpoint.py -v

# 运行特定测试用例
pytest test/test_technique_endpoint.py::TestTechniqueEndpoint::test_get_parent_technique -v

# 查看测试覆盖率
pytest --cov=app --cov-report=html
```

### 前端命令

```bash
# 进入前端目录
cd frontend

# 启动开发服务器 (端口 5173，自动代理 API 请求到 8000)
npm run dev

# 构建生产版本
npm run build

# 预览生产构建
npm run preview
```

### API 文档

启动后端服务器后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 环境配置

### 后端配置

后端使用 `.env` 文件进行配置，支持通过环境变量覆盖默认值。

**重要配置项：**

```bash
# 数据库类型 (sqlite/postgresql/mysql)
DB_TYPE=sqlite

# SQLite 配置
DB_SQLITE_PATH=malapi.db

# API 路径前缀
API_PREFIX=/api/v1

# 是否启用 API 文档
DOCS_ENABLED=True

# 调试模式
DEBUG=False
```

**多数据库支持：**
- **SQLite**: 默认配置，无需额外设置
- **PostgreSQL**: 设置 `DB_TYPE=postgresql` 及 `DB_POSTGRES_*` 相关变量
- **MySQL**: 设置 `DB_TYPE=mysql` 及 `DB_MYSQL_*` 相关变量

**CORS 配置：**
- `CORS_ORIGINS`: 允许的跨域源（JSON 数组格式，逗号分隔），默认 `["http://localhost:3000","http://localhost:8000"]`

**LLM 配置：**
- 使用 DeepSeek API 进行代码分析
- 需设置环境变量 `DEEPSEEK_API_KEY`（或修改 [backend_fastapi/app/services/llm_service.py](backend_fastapi/app/services/llm_service.py#L106) 中的 API key）

### 前端配置

前端使用 `.env` 文件配置环境变量（需要 `VITE_` 前缀）：

```bash
# API 基础 URL
VITE_API_BASE_URL=http://localhost:8000

# 应用标题
VITE_APP_TITLE=MalAPI_MS

# 是否启用调试模式
VITE_DEBUG=true
```

**Vite 代理配置：**
- 开发服务器自动将 `/api` 请求代理到 `http://localhost:8000`
- 生产构建输出目录：`dist/`

## 项目架构

### 后端架构

#### 目录结构

```
backend_fastapi/
├── app/
│   ├── models/              # SQLModel 数据模型定义
│   │   ├── attack_models.py  # 完整表模型定义（含关系）
│   │   ├── model_mitre.py    # MITRE ATT&CK 战术/技术基础模型
│   │   ├── model_component.py # 恶意软件函数基础模型
│   │   └── model_llm.py      # LLM 分析缓存基础模型
│   ├── api/
│   │   └── endpoints.py     # FastAPI 路由端点
│   ├── core/                # 核心配置
│   │   ├── database.py      # 数据库配置（DatabaseManager 单例）
│   │   ├── config.py        # 应用配置（多数据库支持）
│   │   ├── sercurity.py     # 安全相关（待实现）
│   │   └── utils.py         # 工具函数（待实现）
│   ├── services/            # 业务逻辑层
│   │   ├── matrix_service.py # 战术-技术映射服务
│   │   ├── technique_service.py # 技术详情服务
│   │   ├── component_service.py # 组件详情服务
│   │   └── llm_service.py # LLM 分析服务
│   ├── settings.py          # 应用设置统一入口
│   └── main.py              # FastAPI 应用入口（含生命周期管理）
├── main.py                 # 项目根入口（仅占位）
├── database_sqlite3.sql     # 数据库架构文件（参考用）
├── .env                    # 环境配置文件
└── pyproject.toml           # 项目配置
```

#### 应用生命周期

FastAPI 应用通过 `lifespan` 上下文管理器处理启动和关闭：

1. **启动时**: 调用 `init_db()` 自动创建数据库表
2. **关闭时**: 调用 `db_manager.close()` 释放数据库连接

#### 数据模型关系

##### 核心实体

- **MalAPIFunction**: 恶意软件 API 函数主表
  - 包含 `hash_id`, `alias`, `summary`, `cpp_code` 等字段
  - 关系: `children` (一对多), `attack_mappings` (一对多), `llm_analysis_caches` (一对多)

- **FunctionChild**: 函数子组件关系表
  - 用于表示函数之间的层级关系
  - 关系: `parent_function` (多对一)

##### MITRE ATT&CK 框架

- **AttackTactic**: ATT&CK 战术表 (TAxxxx)
  - 包含中英文名称、STIX ID 等字段
  - 关系: `techniques` (多对多，通过 AttackTechniqueTacticLink)

- **AttackTechnique**: ATT&CK 技术表 (Txxxx)
  - 支持子技术层级 (`is_sub_technique`, `parent_technique_id`)
  - 包含 MITRE 描述、检测方法、缓解措施等字段
  - 关系: `tactics` (多对多), `sub_techniques` (自关联)

##### 关联映射

- **AttackMapping**: 函数与 ATT&CK 技术的映射表
  - 关系: `function` (多对一), `technique` (多对一)

- **AttackTechniqueTacticLink**: 技术与战术的多对多中间表
  - 复合主键: `(technique_id, tactic_id)`

##### LLM 分析

- **LLManalysisCache**: LLM 分析缓存表
  - 缓存分析结果以避免重复调用 LLM
  - 包含成本追踪、token 使用、置信度评分

#### 数据库管理

**DatabaseManager 单例模式：**
- `get_db()`: FastAPI 依赖注入，获取数据库会话
- `create_tables()`: 创建所有表
- `drop_tables()`: 删除所有表（危险操作）
- `close()`: 关闭数据库连接

**连接池配置：**
- 默认连接池大小: 5
- 最大溢出数: 10
- 连接超时: 30 秒
- 连接回收: 3600 秒
- 自动连接前测试 (`pool_pre_ping=True`)

### 前端架构

#### 目录结构

```
frontend/
├── src/
│   ├── components/          # 公共组件
│   │   ├── HelloWorld.vue  # 示例组件
│   │   ├── CodeBlock.vue   # 代码高亮显示组件
│   │   └── AnalysisResult.vue # LLM 分析结果显示组件
│   ├── views/              # 页面视图
│   │   ├── MatrixView.vue          # 战术-技术矩阵页面
│   │   ├── TechniqueDetailView.vue # 技术详情页面
│   │   ├── ComponentDetailView.vue # 组件详情页面
│   │   └── SearchView.vue          # 搜索页面
│   ├── layouts/            # 布局组件
│   │   └── DefaultLayout.vue       # 默认布局
│   ├── router/             # 路由配置
│   │   └── index.ts                # Vue Router 配置
│   ├── stores/             # Pinia 状态管理
│   ├── api/                # API 请求封装
│   ├── utils/              # 工具函数
│   ├── App.vue             # 根组件
│   └── main.ts             # 应用入口
├── public/                 # 静态资源
├── .env                   # 环境变量配置
├── vite.config.ts         # Vite 配置
├── tsconfig.json          # TypeScript 配置
└── package.json           # 项目配置
```

#### 路由配置

| 路径 | 名称 | 组件 | 说明 |
|------|------|------|------|
| `/matrix` | Matrix | MatrixView | 战术-技术矩阵页面 |
| `/technique/:techId` | TechniqueDetail | TechniqueDetailView | 技术详情页面 |
| `/component/:id` | ComponentDetail | ComponentDetailView | 组件详情页面 |
| `/search` | Search | SearchView | 搜索页面 |

#### 路径别名
- `@` 指向 `src/` 目录

## 已实现的 API 端点

- `GET /` - 根路径，返回应用基本信息
- `GET /health` - 健康检查端点
- `GET /api/v1/matrix` - 获取战术-技术映射矩阵
- `GET /api/v1/techniques/{tech_id}` - 获取指定技术的详细信息及映射组件列表（父技术包含子技术组件）
- `GET /api/v1/components/{id}` - 获取指定组件的详细信息及映射技术列表
- `GET /api/v1/components/{id}/analysis` - 对指定组件的 C++ 代码进行 LLM 分析
- `GET /api/v1/malware/{hash_value}` - 根据哈希值获取组件列表
- `GET /api/v1/tactic/{tactic_id}` - 获取指定战术的详细信息及所含有的技术列表（父技术包含子技术组件）

## 开发注意事项

### 后端开发

#### SQLModel 模型设计模式

项目使用 SQLModel 的 Base/Table 模式：
- `*Base`: 不包含 ID 的基础模型，用于输入验证
- `*Table`: 继承 Base 并添加 `table=True`，用于数据库表定义

**模型文件组织：**
- `model_mitre.py`: MITRE 相关基础模型
- `model_component.py`: 恶意软件函数相关基础模型
- `model_llm.py`: LLM 分析缓存基础模型
- `attack_models.py`: 集成所有模型并定义关系

#### 关系定义

- 使用 `Relationship()` 定义 ORM 关系
- `back_populates` 参数确保双向关系正确
- 多对多关系需要单独的关联模型 (如 `AttackTechniqueTacticLink`)

#### 时间戳

所有表使用 `datetime.datetime.now()` 作为默认时间戳工厂函数。

#### 配置系统

- **Settings**: 主配置类，包含所有配置项
- **DatabaseSettings**: 数据库专用配置类
- **get_settings()**: 使用 `@lru_cache()` 确保配置只加载一次
- 环境变量前缀 `DB_` 用于数据库配置

### 前端开发

- 所有前端代码使用 TypeScript 编写
- 组件使用 Vue 3 Composition API
- API 请求使用 Axios，统一配置 `VITE_API_BASE_URL`
- 开发模式下自动代理 `/api` 请求到后端

## 项目状态

当前项目进展：
- ✅ 数据模型已完整定义
- ✅ 数据库管理器已实现（单例模式）
- ✅ 配置系统已实现（多数据库支持）
- ✅ FastAPI 应用入口已实现（生命周期管理）
- ✅ 矩阵服务已实现
- ✅ 技术详情服务已实现（含子技术组件合并）
- ✅ 组件服务已实现
- ✅ LLM 分析服务已实现（DeepSeek 集成）
- ✅ `/api/v1/matrix` 端点已实现
- ✅ `/api/v1/techniques/{tech_id}` 端点已实现
- ✅ `/api/v1/components/{id}` 端点已实现
- ✅ `/api/v1/components/{id}/analysis` 端点已实现
- ✅ `/api/v1/malware/{hash_value}` 端点已实现
- ✅ `/api/v1/tactic/{tactic_id}` 端点已实现
- ✅ 前端 Vue 3 项目已搭建
- ✅ 前端路由配置已完成
- ⚠️  API 端点较少，需要扩展更多业务功能（如 POST/PUT/DELETE 操作）
- ⚠️  服务层 (`services/`) 需要补充更多业务逻辑
- ⚠️  安全模块 (`sercurity.py`) 待实现
- ⚠️  工具函数 (`utils.py`) 待实现
- ⚠️  LLM 分析结果未持久化到缓存表

## 下一步建议

- 实现搜索 API：后端需要添加搜索接口，前端 SearchView.vue 中的 TODO 标记了这一点
- 完善错误处理：添加 404、401 等错误处理逻辑
- 添加加载状态：为所有 API 请求添加加载动画
- 添加分页：如果数据量大，需要添加分页功能
- 测试和调试：在浏览器开发者工具中测试各功能
