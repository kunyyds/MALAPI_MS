from typing import Optional, List
from sqlmodel import Field, Relationship, SQLModel, create_engine, Session


class Employee(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    position: str
    # 自引用外键：经理ID
    manager_id: Optional[int] = Field(default=None, foreign_key="employee.id")
    # 下属员工列表
    subordinates: List["Employee"] = Relationship(
        back_populates="manager", sa_relationship_kwargs={"remote_side": "Employee.id"}
    )
    # 经理对象
    manager: Optional["Employee"] = Relationship(back_populates="subordinates")


# 初始化数据库并测试
engine = create_engine("sqlite:///employees.db", echo=True)
SQLModel.metadata.drop_all(engine)
SQLModel.metadata.create_all(engine)
with Session(engine) as session:
    ceo = Employee(name="Alice", position="CEO")
    manager = Employee(name="Bob", position="Manager", manager=ceo)
    # manager2 = Employee(name="Bob2", position="Manager", manager=ceo)
    staff = Employee(name="Charlie", position="Staff", manager=manager)
    session.add(ceo)
    session.commit()
    # 查询CEO的下属
    ceo_from_db = session.get(Employee, ceo.id)
    #    print([e for e in ceo_from_db.subordinates]) # ['Bob']
    print(ceo_from_db.subordinates)
    # position='Manager' id=1 manager_id=None name='Bob2'
    # id=2 manager_id=1 name='Bob' position='Manager'
