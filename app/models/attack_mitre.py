from sqlmodel import SQLModel, Field, Relationship
from typing import List, Optional
import datetime

# --- 中间关联表模型 ---
# 用于关联攻击技术和战术的多对多关系
class AttackTechniqueTacticLink(SQLModel, table=True):
    """
    关联攻击技术和战术的多对多关系表。
    """
    __tablename__ = "attack_technique_tactics"
    
    # 复合主键
    technique_id: str = Field(
        default=...,
        foreign_key="attack_techniques.technique_id",
        primary_key=True,
        max_length=20
    )
    tactic_id: str = Field(
        default=...,
        foreign_key="attack_tactics.tactic_id",
        primary_key=True,
        max_length=20
    )
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)


# --- 主数据模型 ---

class AttackTacticBase(SQLModel):
    """
    ATT&CK战术的基础模型 (不包含ID)。
    """
    tactic_id: str = Field(unique=True, index=True, max_length=20)
    tactic_name_en: str = Field(index=True, max_length=255)
    tactic_name_cn: Optional[str] = Field(default=None, max_length=255) # 根据注释，值可能为NULL
    description: Optional[str] = Field(default=None)
    stix_id: Optional[str] = Field(default=None, max_length=100)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.now)

class AttackTactic(AttackTacticBase, table=True):
    """
    ATT&CK战术表。
    """
    __tablename__ = "attack_tactics"

    id: Optional[int] = Field(default=None, primary_key=True)
    # 反向关系：一个战术可以对应多个技术
    techniques: List["AttackTechnique"] = Relationship(
        back_populates="tactics",
        link_model=AttackTechniqueTacticLink
    )


class AttackTechniqueBase(SQLModel):
    """
    ATT&CK技术的基础模型 (不包含ID)。
    """
    technique_id: str = Field(unique=True, index=True, max_length=20)
    technique_name: str = Field(max_length=255)
    is_sub_technique: bool = Field(default=False)
    parent_technique_id: Optional[str] = Field(default=None, max_length=20)
    
    description: Optional[str] = Field(default=None)
    
    mitre_description: Optional[str] = Field(default=None)
    mitre_url: Optional[str] = Field(default=None, max_length=500)
    mitre_detection: Optional[str] = Field(default=None)
    mitre_mitigation: Optional[str] = Field(default=None)
    mitre_data_sources: Optional[str] = Field(default=None)
    mitre_updated_at: Optional[datetime.datetime] = Field(default=None)
    
    stix_id: Optional[str] = Field(default=None, max_length=100)
    platforms: Optional[str] = Field(default=None, max_length=500)
    revoked: bool = Field(default=False)
    deprecated: bool = Field(default=False)
    
    data_source: str = Field(default='stix_enterprise', max_length=50)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.now)

class AttackTechnique(AttackTechniqueBase, table=True):
    """
    ATT&CK技术表。
    """
    __tablename__ = "attack_techniques"

    id: Optional[int] = Field(default=None, primary_key=True)
    # 反向关系：一个技术可以属于多个战术
    tactics: List[AttackTactic] = Relationship(
        back_populates="techniques",
        link_model=AttackTechniqueTacticLink
    )
    # 正向关系：如果是子技术，指向父技术
    parent_technique: Optional["AttackTechnique"] = Relationship(
        sa_relationship_kwargs={
            "foreign_keys": "[AttackTechnique.parent_technique_id]",
        }
    )
    # 反向关系：一个父技术可以有多个子技术
    sub_techniques: List["AttackTechnique"] = Relationship(
        back_populates="parent_technique"
    )