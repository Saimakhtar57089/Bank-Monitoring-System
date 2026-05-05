from pydantic import BaseModel
from datetime import datetime
from app.models.case import CaseStatusEnum
from typing import Optional, List

class CaseBase(BaseModel):
    title: str
    description: Optional[str] = None
    alert_ids: Optional[List[int]] = None

class CaseCreate(CaseBase):
    pass

class CaseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[CaseStatusEnum] = None
    notes: Optional[str] = None
    alert_ids: Optional[List[int]] = None

class CaseResponse(CaseBase):
    id: int
    status: CaseStatusEnum
    created_by: int
    notes: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
