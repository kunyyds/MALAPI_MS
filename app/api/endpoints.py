"""
API 端点定义
"""

from typing import Dict

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.core.database import get_db
from app.services.matrix_service import get_matrix_data

router = APIRouter()


@router.get("/matrix", response_model=Dict[str, dict])
async def get_tactics_techniques_matrix(db: Session = Depends(get_db)):
    """
    获取战术-技术映射矩阵，包含父子技术层级

    返回格式：
    {
      "TA0001": {
        "tactic_name_en": "Initial Access",
        "tactic_name_cn": "初始访问",
        "techniques": [
          {
            "id": "T1190",
            "name": "Exploit Public-Facing Application",
            "api_count": 0,
            "sub_techniques": [
              {
                "id": "T1190.001",
                "name": "...",
                "api_count": 0
              }
            ]
          }
        ]
      }
    }
    """
    return get_matrix_data(db)
