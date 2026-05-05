from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.sql import func
from app.database import Base
import enum

class TransactionStatusEnum(str, enum.Enum):
    normal = "normal"
    flagged = "flagged"
    blocked = "blocked"

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(String, nullable=False, index=True)
    amount = Column(Integer, nullable=False)
    currency = Column(String, default="INR")
    merchant = Column(String, nullable=False)
    category = Column(String)
    country = Column(String, nullable=False)
    ip_address = Column(String)
    device_id = Column(String)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(Enum(TransactionStatusEnum), default=TransactionStatusEnum.normal)
