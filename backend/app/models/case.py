from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, ARRAY, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class CaseStatusEnum(str, enum.Enum):
    open = "open"
    investigating = "investigating"
    closed = "closed"

class Case(Base):
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    status = Column(Enum(CaseStatusEnum), default=CaseStatusEnum.open)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    alert_ids = Column(ARRAY(Integer))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    creator = relationship("User")
