from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
import datetime

if TYPE_CHECKING:
    from app.models.attack_components import MalAPIFunction 

# --- 主数据模型 ---

class LLManalysisCacheBase(SQLModel):
    """
    LLM分析缓存的基础模型 (不包含ID)。
    """
    function_id: int = Field(foreign_key="malapi_functions.id") # 指向恶意软件组件信息表
    analysis_type: str = Field(max_length=50)
    llm_model: Optional[str] = Field(default=None, max_length=100)
    analysis_result: Optional[str] = Field(default=None)
    # confidence_score: Optional[float] = Field(default=None)
    token_usage: Optional[int] = Field(default=None)
    cost_usd: Optional[float] = Field(default=None, max_digits=10, decimal_places=4)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    expires_at: Optional[datetime.datetime] = Field(default=None)

class LLManalysisCache(LLManalysisCacheBase, table=True):
    """
    LLM分析缓存表。
    """
    __tablename__ = "llm_analysis_cache"

    id: Optional[int] = Field(default=None, primary_key=True)
    # 正向关系：指向对应的函数
    function: Optional["MalAPIFunction"] = Relationship(back_populates="llm_analysis_caches")

'''
class AttackPlanHistoryBase(SQLModel):
    """
    攻击计划历史的基础模型 (不包含ID)。
    """
    plan_id: str = Field(unique=True, max_length=100)
    objective: str = Field() # TEXT 类型
    selected_techniques: Optional[str] = Field(default=None) # JSON 作为文本存储
    constraints: Optional[str] = Field(default=None) # JSON 作为文本存储
    environment: Optional[str] = Field(default=None)
    plan_result: Optional[str] = Field(default=None) # JSON 作为文本存储
    risk_assessment: Optional[str] = Field(default=None)
    llm_model: Optional[str] = Field(default=None, max_length=100)
    token_usage: Optional[int] = Field(default=None)
    cost_usd: Optional[float] = Field(default=None, max_digits=10, decimal_places=4)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)

class AttackPlanHistory(AttackPlanHistoryBase, table=True):
    """
    攻击计划历史表。
    """
    __tablename__ = "attack_plan_history"

    id: Optional[int] = Field(default=None, primary_key=True)


class UsageStatisticsBase(SQLModel):
    """
    使用统计的基础模型 (不包含ID)。
    """
    date: datetime.datetime = Field(index=True) # 根据UNIQUE INDEX ix_usage_statistics_date, date是唯一的
    total_requests: Optional[int] = Field(default=None)
    llm_requests: Optional[int] = Field(default=None)
    search_requests: Optional[int] = Field(default=None)
    total_tokens: Optional[int] = Field(default=None)
    total_cost: Optional[float] = Field(default=None, max_digits=10, decimal_places=4)
    unique_users: Optional[int] = Field(default=None)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.now)

class UsageStatistics(UsageStatisticsBase, table=True):
    """
    使用统计表。
    """
    __tablename__ = "usage_statistics"

    id: Optional[int] = Field(default=None, primary_key=True)
'''