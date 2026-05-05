from pydantic import BaseModel
from datetime import datetime
from app.models.transaction import TransactionStatusEnum
from typing import Optional

class TransactionBase(BaseModel):
    account_id: str
    amount: int
    currency: str = "INR"
    merchant: str
    category: Optional[str] = None
    country: str
    ip_address: Optional[str] = None
    device_id: Optional[str] = None

class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: int
    timestamp: datetime
    status: TransactionStatusEnum

    class Config:
        from_attributes = True
