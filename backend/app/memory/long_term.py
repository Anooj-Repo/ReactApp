import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import Session
from backend.app.core.database import Base

def utc_now():
    return datetime.now(timezone.utc)

class CustomerMemoryRecord(Base):
    __tablename__ = "customer_memories"

    id = Column(String, primary_key=True, index=True)
    customer_id = Column(String, ForeignKey("customer_profiles.id"), nullable=False)
    memory_type = Column(String, nullable=False) # e.g. "onboarding_attempt", "risk_flag", "product_preference"
    content = Column(Text, nullable=False) # Serialized memory details
    created_at = Column(DateTime, default=utc_now, nullable=False)

class LongTermMemoryManager:
    """Long-term customer memory persistence manager backed by SQLite."""

    def add_memory(self, db: Session, customer_id: str, memory_type: str, content: str) -> CustomerMemoryRecord:
        record = CustomerMemoryRecord(
            id=str(uuid.uuid4()),
            customer_id=customer_id,
            memory_type=memory_type,
            content=content
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def get_customer_memories(self, db: Session, customer_id: str, memory_type: str = None) -> List[Dict[str, Any]]:
        query = db.query(CustomerMemoryRecord).filter(CustomerMemoryRecord.customer_id == customer_id)
        if memory_type:
            query = query.filter(CustomerMemoryRecord.memory_type == memory_type)
        records = query.order_by(CustomerMemoryRecord.created_at.desc()).all()
        
        return [
            {
                "id": r.id,
                "customer_id": r.customer_id,
                "memory_type": r.memory_type,
                "content": r.content,
                "created_at": r.created_at.isoformat()
            }
            for r in records
        ]

# Singleton long-term memory manager
long_term_memory = LongTermMemoryManager()
