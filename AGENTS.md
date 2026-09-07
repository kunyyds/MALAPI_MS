# AGENTS.md

This file provides guidance for AI coding agents working in this repository.

## Project Overview

MalAPI_MS is a malware API component management system focusing on malware API functions and MITRE ATT&CK framework mapping analysis.

- **Backend**: Python 3.13+ / FastAPI / SQLModel
- **Frontend**: Vue 3 / TypeScript / Element Plus
- **Root**: `/home/mine/workspace/MalAPI_MS/`

---

## Build, Lint, and Test Commands

### Backend Commands

```bash
cd backend_fastapi

# Install dependencies (uv)
uv sync

# Activate virtual environment
source .venv/bin/activate

# Start FastAPI server (port 8000)
uv run -m app.main
# or
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Create database tables
python -c "from app.core.database import db_manager; db_manager.create_tables()"

# Reset database (dangerous!)
python -c "from app.core.database import reset_db; reset_db()"

# Run all tests
pytest

# Run specific test file (verbose)
pytest test/test_technique_endpoint.py -v

# Run specific test case
pytest test/test_technique_endpoint.py::TestTechniqueEndpoint::test_get_parent_technique -v

# View test coverage
pytest --cov=app --cov-report=html

# Format code (black is installed)
black app/

# Type check (install mypy separately if needed)
# mypy app/
```

### Frontend Commands

```bash
cd frontend

# Install dependencies
npm install

# Start dev server (port 5173, proxies /api to 8000)
npm run dev

# Build for production (runs type check + vite build)
npm run build

# Preview production build
npm run preview
```

---

## Code Style Guidelines

### Python (Backend)

**Formatting:**
- 4-space indentation (no tabs)
- Line length: 88 characters (black default)
- Use `black` for automatic formatting

**Naming Conventions:**
- `snake_case` for variables, functions, and module names
- `PascalCase` for classes and table models
- `UPPER_SNAKE_CASE` for constants
- Prefix private methods with `_`

**Imports:**
- Standard library imports first, then third-party, then local
- Sort imports alphabetically within each group
- Use explicit relative imports for local modules

```python
# Correct import style
from typing import Optional, List
from sqlmodel import Field, Relationship
from app.models.model_mitre import AttackTacticBase
```

**Type Hints:**
- Always use type hints for function parameters and return values
- Use `Optional[X]` instead of `X | None` for compatibility
- Import types from `typing` module

**Docstrings:**
- Use triple double quotes `"""`
- Include Args, Returns, and Raises sections for functions
- Write in English

```python
def get_component_details(db: Session, component_id: int) -> Optional[Dict]:
    """
    Get component details and mapped techniques list.

    Args:
        db: Database session
        component_id: Component ID (primary key of MalAPIFunction)

    Returns:
        Component details dict or None if not found.

    Raises:
        ValueError: If data format is invalid.
    """
```

**SQLModel Patterns:**
- Use `*Base` suffix for input/validation models (no ID field)
- Use `*Table` suffix for actual database tables (`table=True`)
- Define relationships with `Relationship()` and `back_populates`
- Use explicit `__tablename__` for table models

```python
class MalAPIFunction(MalAPIFunctionBase, table=True):
    __tablename__ = "malapi_functions"
    id: Optional[int] = Field(default=None, primary_key=True)
    children: List["FunctionChild"] = Relationship(back_populates="parent_function")
```

**Error Handling:**
- Use FastAPI's `HTTPException` for API errors
- Return appropriate HTTP status codes (404, 400, 500, etc.)
- Validate inputs with Pydantic models

### TypeScript/Vue (Frontend)

**Formatting:**
- 2-space indentation
- Use single quotes for strings

**Naming Conventions:**
- `camelCase` for variables, functions, and props
- `PascalCase` for Vue components and classes
- `SCREAMING_SNAKE_CASE` for constants

**Component Structure (Vue 3 Composition API):**
```typescript
<script setup lang="ts">
// Imports at top
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'

// Type definitions
interface ComponentProps {
  title: string
}

// Props with defineProps
defineProps<ComponentProps>()

// Composables use composable prefix
const route = useRoute()
</script>

<template>
  <div class="component-name">
    <!-- Template content -->
  </div>
</template>

<style scoped>
/* Scoped styles */
</style>
```

**TypeScript Rules:**
- Enable strict mode in tsconfig
- Use interfaces for props and data structures
- Avoid `any` type - use proper types or `unknown`
- Use `type` for unions and intersections

**Imports:**
- Use `@/` alias for `src/` imports
- Group imports: Vue imports, third-party, local imports
- Sort alphabetically within groups

```typescript
import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
```

**State Management (Pinia):**
```typescript
// stores/counter.ts
import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useCounterStore = defineStore('counter', () => {
  const count = ref(0)
  function increment() {
    count.value++
  }
  return { count, increment }
})
```

**API Calls (Axios):**
- Use centralized API configuration
- Handle errors consistently
- Return typed responses

---

## Architecture Patterns

### Backend Layer Order
1. **models/** - SQLModel definitions (Base → Table)
2. **core/** - Database config, settings, utilities
3. **services/** - Business logic (independent of HTTP)
4. **api/** - FastAPI endpoints (route handling only)

### Frontend Component Order
1. **views/** - Page-level components
2. **components/** - Reusable UI components
3. **stores/** - Pinia state stores
4. **api/** - Axios request wrappers
5. **utils/** - Helper functions

---

## Testing Guidelines

### Backend Tests (pytest)
- Place tests in `test/` directory
- Use `TestClient` from FastAPI for endpoint testing
- Group related tests in classes
- Use descriptive test names: `test_<method>_<scenario>`

```python
class TestTechniqueEndpoint:
    def test_get_parent_technique(self, client: TestClient):
        response = client.get("/api/v1/techniques/T1190")
        assert response.status_code == 200
```

**Test fixtures:**
- Define fixtures in `conftest.py`
- Use `pytest.fixture` decorator
- Pass fixtures as parameters to test functions

---

## Important Notes

- **No Cursor/Copilot rules exist** - add to `.cursor/rules/` or `.github/copilot-instructions.md` if created
- LLM analysis uses DeepSeek API - set `DEEPSEEK_API_KEY` environment variable
- Database: SQLite by default, configurable to PostgreSQL/MySQL via `.env`
- Frontend proxies `/api` requests to backend in dev mode
- Run `vue-tsc` before build to catch type errors
