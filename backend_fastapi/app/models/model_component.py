from sqlmodel import SQLModel, Field, Relationship
from typing import List, Optional
import datetime

# --- 主数据模型 ---


class MalAPIFunctionBase(SQLModel):
    """
    恶意软件API函数的基础模型 (不包含ID)。
    """

    hash_id: str = Field(index=True, max_length=40)
    alias: str = Field(index=True, max_length=255)
    root_function: Optional[str] = Field(default=None, max_length=255)
    summary: Optional[str] = Field(default=None)
    cpp_code: Optional[str] = Field(default=None)  # LONGTEXT 可以用 str 表示
    cpp_filepath: Optional[str] = Field(default=None, max_length=500)
    manifest_json: Optional[str] = Field(default=None)  # JSON 作为文本存储
    tries: int = Field(default=1)
    status: str = Field(default="ok", max_length=20)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.now)


class FunctionChildBase(SQLModel):
    """
    函数子组件的基础模型 (不包含ID)。
    """

    parent_function_id: int = Field(foreign_key="malapi_functions.id")
    child_function_name: str = Field(max_length=255)
    child_alias: Optional[str] = Field(default=None, max_length=255)
    child_description: Optional[str] = Field(default=None)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)


class MalAPIMetadataBase(SQLModel):
    """
    MalAPI元数据的基础模型 (不包含ID)。
    """

    hash_id: str = Field(unique=True, max_length=40)
    source_hlil_path: Optional[str] = Field(default=None, max_length=500)
    alias_map_json_path: Optional[str] = Field(default=None, max_length=500)
    generated_cpp_path: Optional[str] = Field(default=None, max_length=500)
    total_functions: Optional[int] = Field(default=None)
    processing_status: Optional[str] = Field(default=None, max_length=20)
    error_message: Optional[str] = Field(default=None)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.now)


class AttackMappingBase(SQLModel):
    """
    ATT&CK映射的基础模型 (不包含ID)。
    """

    function_id: int = Field(foreign_key="malapi_functions.id")
    technique_id: str = Field(foreign_key="attack_techniques.technique_id")
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
