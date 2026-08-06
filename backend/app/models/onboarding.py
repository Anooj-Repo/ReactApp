import enum
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from backend.app.core.database import Base

def utc_now():
    return datetime.now(timezone.utc)

class ApplicationStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_KYC = "pending_kyc"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    HITL_REQUIRED = "hitl_required"

class OnboardingApplication(Base):
    __tablename__ = "onboarding_applications"

    id = Column(String, primary_key=True, index=True)
    customer_id = Column(String, ForeignKey("customer_profiles.id"), nullable=False)
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.DRAFT, nullable=False)
    risk_score = Column(Float, default=0.0, nullable=False)
    confidence_score = Column(Float, default=100.0, nullable=False)
    recommended_product = Column(String, nullable=True)
    agent_reasoning_log = Column(Text, nullable=True) # JSON or structured log
    step_history = Column(Text, nullable=True) # Serialized execution path
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    customer = relationship("CustomerProfile", backref="applications")
