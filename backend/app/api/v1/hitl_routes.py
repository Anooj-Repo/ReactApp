from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import require_admin
from backend.app.models.user import User
from backend.app.models.audit import AuditLog
from backend.app.services.hitl_service import hitl_service

router = APIRouter(tags=["Human-in-the-Loop (HITL) Operations"])

class HITLDecisionRequest(BaseModel):
    decision: str = Field(..., description="Decision choice: 'approved', 'rejected', or 'overridden'")
    review_notes: str = Field(..., min_length=2, description="Mandatory analyst review notes")
    override_risk_score: Optional[float] = Field(None, ge=0.0, le=100.0, description="Optional overridden risk score")

@router.get("/hitl/tasks")
def list_hitl_tasks(
    status: Optional[str] = "pending",
    task_type: Optional[str] = None,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin)
):
    """Admin endpoint to retrieve pending and reviewed Human-in-the-Loop tasks."""
    tasks = hitl_service.list_tasks(db=db, status_filter=status, task_type_filter=task_type)
    return {
        "total_tasks": len(tasks),
        "status_filter": status,
        "tasks": tasks
    }

@router.get("/hitl/tasks/{task_id}")
def get_hitl_task_details(
    task_id: str,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin)
):
    """Admin endpoint to fetch complete serialized context payload and reasoning logs for a HITL task."""
    try:
        task_details = hitl_service.get_task_details(db=db, task_id=task_id)
        return task_details
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ve))

@router.post("/hitl/tasks/{task_id}/decision")
def submit_hitl_decision(
    task_id: str,
    payload: HITLDecisionRequest,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin)
):
    """Admin endpoint to submit human decision (Approve, Reject, Override), resume state, and trigger provisioning."""
    try:
        result = hitl_service.process_decision(
            db=db,
            admin_user=admin_user,
            task_id=task_id,
            decision=payload.decision,
            review_notes=payload.review_notes,
            override_risk_score=payload.override_risk_score
        )
        return result
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"HITL Decision failed: {str(e)}")

@router.get("/audit/logs")
def list_audit_logs(
    limit: int = 50,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin)
):
    """Admin endpoint to inspect immutable compliance and operational audit trails."""
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(limit).all()
    result = []
    for l in logs:
        result.append({
            "id": l.id,
            "event_type": l.event_type,
            "user_id": l.user_id,
            "action_details": l.action_details,
            "ip_address": l.ip_address,
            "timestamp": l.timestamp.isoformat()
        })
    return {
        "count": len(result),
        "audit_logs": result
    }
