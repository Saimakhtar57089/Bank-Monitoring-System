from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class SeverityEnum(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class AlertStatusEnum(str, enum.Enum):
    open = "open"
    reviewing = "reviewing"
    dismissed = "dismissed"
    escalated = "escalated"

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)
    alert_type = Column(String, nullable=False)
    severity = Column(Enum(SeverityEnum), nullable=False)
    risk_score = Column(Integer, nullable=False)
    rule_triggered = Column(String)
    status = Column(Enum(AlertStatusEnum), default=AlertStatusEnum.open)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    transaction = relationship("Transaction")
    assigned_user = relationship("User")
