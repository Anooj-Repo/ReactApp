from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from backend.app.core.database import Base

def utc_now():
    return datetime.now(timezone.utc)

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, index=True)
    event_type = Column(String, nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=True)
    action_details = Column(Text, nullable=False) # JSON payload
    ip_address = Column(String, nullable=True)
    timestamp = Column(DateTime, default=utc_now, nullable=False)

    user = relationship("User", backref="audit_logs")
