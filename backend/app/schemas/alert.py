from pydantic import BaseModel
from datetime import datetime
from app.models.alert import SeverityEnum, AlertStatusEnum
from typing import Optional
from app.schemas.transaction import TransactionResponse

class AlertBase(BaseModel):
    transaction_id: int
    alert_type: str
    severity: SeverityEnum
    risk_score: int
    rule_triggered: Optional[str] = None

class AlertCreate(AlertBase):
    pass

class AlertUpdate(BaseModel):
    status: Optional[AlertStatusEnum] = None
    assigned_to: Optional[int] = None

class AlertResponse(AlertBase):
    id: int
    status: AlertStatusEnum
    assigned_to: Optional[int] = None
    created_at: datetime
    transaction: Optional[TransactionResponse] = None

    class Config:
        from_attributes = True
