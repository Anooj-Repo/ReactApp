import enum
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from backend.app.core.database import Base

def utc_now():
    return datetime.now(timezone.utc)

class HITLTaskStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    OVERRIDDEN = "overridden"

class HITLTaskType(str, enum.Enum):
    ONBOARDING_APPROVAL = "onboarding_approval"
    FRAUD_INVESTIGATION = "fraud_investigation"
    KYC_DISCREPANCY = "kyc_discrepancy"

class HITLTask(Base):
    __tablename__ = "hitl_tasks"

    id = Column(String, primary_key=True, index=True)
    task_type = Column(Enum(HITLTaskType), nullable=False)
    application_id = Column(String, ForeignKey("onboarding_applications.id"), nullable=True)
    transaction_id = Column(String, ForeignKey("transactions.id"), nullable=True)
    customer_id = Column(String, ForeignKey("customer_profiles.id"), nullable=False)
    trigger_reason = Column(String, nullable=False)
    risk_score = Column(Float, default=0.0, nullable=False)
    confidence_score = Column(Float, default=0.0, nullable=False)
    context_payload = Column(Text, nullable=False) # Serialized JSON state for resumption
    status = Column(Enum(HITLTaskStatus), default=HITLTaskStatus.PENDING, nullable=False)
    reviewer_id = Column(String, ForeignKey("users.id"), nullable=True)
    review_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    reviewer = relationship("User", foreign_keys=[reviewer_id])
