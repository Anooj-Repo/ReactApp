import enum
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from backend.app.core.database import Base

def utc_now():
    return datetime.now(timezone.utc)

class FraudSeverity(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class FraudAlertStatus(str, enum.Enum):
    NEW = "new"
    UNDER_INVESTIGATION = "under_investigation"
    CONFIRMED_FRAUD = "confirmed_fraud"
    FALSE_POSITIVE = "false_positive"
    RESOLVED = "resolved"

class FraudAlert(Base):
    __tablename__ = "fraud_alerts"

    id = Column(String, primary_key=True, index=True)
    transaction_id = Column(String, ForeignKey("transactions.id"), nullable=False)
    customer_id = Column(String, ForeignKey("customer_profiles.id"), nullable=False)
    fraud_type = Column(String, nullable=False) # e.g. "Impossible Travel", "Velocity Spike"
    severity = Column(Enum(FraudSeverity), default=FraudSeverity.MEDIUM, nullable=False)
    status = Column(Enum(FraudAlertStatus), default=FraudAlertStatus.NEW, nullable=False)
    risk_score = Column(Float, default=0.0, nullable=False)
    ai_reasoning = Column(Text, nullable=True)
    analyst_notes = Column(Text, nullable=True)
    assigned_admin_id = Column(String, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    transaction = relationship("Transaction", backref="alerts")
    customer = relationship("CustomerProfile", backref="fraud_alerts")
    assigned_admin = relationship("User", foreign_keys=[assigned_admin_id])
