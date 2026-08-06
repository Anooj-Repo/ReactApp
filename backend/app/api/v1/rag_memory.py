from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user, require_admin
from backend.app.models.user import User
from backend.app.rag.retriever import query_rag_knowledge
from backend.app.rag.ingest import ingest_all_documents
from backend.app.memory.long_term import long_term_memory

router = APIRouter(tags=["RAG Knowledge Engine & Memory"])

class RAGQueryRequest(BaseModel):
    query: str = Field(..., min_length=2, description="Question or search query for policy/SOW documents")
    doc_type: Optional[str] = Field(None, description="Optional document filter: policy, sow, or product_catalog")
    top_k: Optional[int] = Field(3, ge=1, le=10, description="Number of document chunks to retrieve")

class MemoryCreateRequest(BaseModel):
    memory_type: str = Field(..., description="Type of memory: onboarding_attempt, risk_flag, product_preference")
    content: str = Field(..., description="Memory details string or JSON payload")

@router.post("/rag/query")
def query_rag_endpoint(payload: RAGQueryRequest):
    """Query Policy, SOW, and Product Catalog knowledge base with grounded QA and source references."""
    try:
        result = query_rag_knowledge(
            user_query=payload.query,
            doc_type_filter=payload.doc_type,
            top_k=payload.top_k or 3
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"RAG Query processing failed: {str(e)}"
        )

@router.post("/rag/ingest")
def reingest_rag_documents(admin_user: User = Depends(require_admin)):
    """Admin endpoint to trigger re-ingestion and vector indexing of all markdown Policy/SOW documents."""
    count = ingest_all_documents()
    return {
        "status": "success",
        "message": f"Successfully ingested and indexed {count} document chunks into vector store."
    }

@router.get("/memory/customer/{customer_id}")
def get_customer_long_term_memories(
    customer_id: str,
    memory_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieves long-term interaction memory records for a given customer."""
    memories = long_term_memory.get_customer_memories(db=db, customer_id=customer_id, memory_type=memory_type)
    return {
        "customer_id": customer_id,
        "memory_count": len(memories),
        "memories": memories
    }

@router.post("/memory/customer/{customer_id}", status_code=status.HTTP_201_CREATED)
def record_customer_memory(
    customer_id: str,
    payload: MemoryCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Records a new long-term memory entry for a customer profile."""
    rec = long_term_memory.add_memory(
        db=db,
        customer_id=customer_id,
        memory_type=payload.memory_type,
        content=payload.content
    )
    return {
        "status": "created",
        "memory_id": rec.id,
        "customer_id": customer_id,
        "memory_type": rec.memory_type
    }
