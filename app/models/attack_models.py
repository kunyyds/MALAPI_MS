from typing import Optional, List
from sqlmodel import Field, Relationship

from app.models.model_mitre import (
    AttackTacticBase,
    AttackTechniqueBase,
    AttackTechniqueTacticLink,
)
from app.models.model_component import (
    AttackMappingBase,
    MalAPIFunctionBase,
    FunctionChildBase,
    MalAPIMetadataBase,
)
from app.models.model_llm import (
    LLManalysisCacheBase,
    AttackPathAnalysisCacheBase,
)


class MalAPIFunction(MalAPIFunctionBase, table=True):
    """
    恶意软件API函数表。
    """

    __tablename__ = "malapi_functions"

    id: Optional[int] = Field(default=None, primary_key=True)
    # 反向关系：一个父函数可以有多个子函数
    children: List["FunctionChild"] = Relationship(back_populates="parent_function")
    # 反向关系：一个函数可以有多个ATT&CK映射
    attack_mappings: List["AttackMapping"] = Relationship(back_populates="function")
    # 反向关系：一个函数可以有多个LLM分析缓存记录
    llm_analysis_caches: List["LLManalysisCache"] = Relationship(
        back_populates="function"
    )


class FunctionChild(FunctionChildBase, table=True):
    """
    函数子组件表。
    """

    __tablename__ = "function_children"

    id: Optional[int] = Field(default=None, primary_key=True)
    # 正向关系：指向父函数
    parent_function: Optional[MalAPIFunction] = Relationship(back_populates="children")


class MalAPIMetadata(MalAPIMetadataBase, table=True):
    """
    MalAPI元数据表。
    """

    __tablename__ = "malapi_metadata"

    id: Optional[int] = Field(default=None, primary_key=True)


class AttackTactic(AttackTacticBase, table=True):
    """
    ATT&CK战术表。
    """

    __tablename__ = "attack_tactics"

    id: Optional[int] = Field(default=None, primary_key=True)
    # 反向关系：一个战术可以对应多个技术
    techniques: List["AttackTechnique"] = Relationship(
        back_populates="tactics", link_model=AttackTechniqueTacticLink
    )


class AttackTechnique(AttackTechniqueBase, table=True):
    """
    ATT&CK技术表。
    """

    __tablename__ = "attack_techniques"

    id: Optional[int] = Field(default=None, primary_key=True)

    # 反向关系：一个技术可以属于多个战术
    tactics: List[AttackTactic] = Relationship(
        back_populates="techniques", link_model=AttackTechniqueTacticLink
    )
    attack_mappings: List["AttackMapping"] = Relationship(back_populates="technique")

    # 自引用关系：父子技术层级
    # 正向关系：如果是子技术，指向父技术
    # parent_technique: Optional["AttackTechnique"] = Relationship(
    #     back_populates="sub_techniques"
    # )
    parent_technique: Optional["AttackTechnique"] = Relationship(
        back_populates="sub_techniques",
        sa_relationship_kwargs={
            "foreign_keys": "AttackTechnique.parent_technique_id",
            "remote_side": "AttackTechnique.id",
        },
    )
    # 反向关系：一个父技术可以有多个子技术
    # sub_techniques: List["AttackTechnique"] = Relationship(
    #     back_populates="parent_technique",
    #     sa_relationship_kwargs={
    #         # "order_by": "AttackTechnique.technique_id",
    #         "remote_side": "AttackTechnique.id"
    #     }
    # )
    sub_techniques: List["AttackTechnique"] = Relationship(
        back_populates="parent_technique",
    )


class AttackMapping(AttackMappingBase, table=True):
    """
    ATT&CK映射表 (组件与技术之间的关联)。
    """

    __tablename__ = "attack_mappings"

    id: Optional[int] = Field(default=None, primary_key=True)
    # 正向关系：指向对应的组件
    function: Optional[MalAPIFunction] = Relationship(back_populates="attack_mappings")
    # 正向关系：指向对应的攻击技术
    technique: Optional["AttackTechnique"] = Relationship(
        back_populates="attack_mappings"
    )


class LLManalysisCache(LLManalysisCacheBase, table=True):
    """
    LLM分析缓存表。
    """

    __tablename__ = "llm_analysis_cache"

    id: Optional[int] = Field(default=None, primary_key=True)
    # 正向关系：指向对应的函数
    function: Optional["MalAPIFunction"] = Relationship(
        back_populates="llm_analysis_caches"
    )


class AttackPathAnalysisCache(AttackPathAnalysisCacheBase, table=True):
    __tablename__ = "attack_path_analysis_cache"

    id: Optional[int] = Field(default=None, primary_key=True)
