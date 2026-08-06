import uuid
import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from backend.app.models.hitl import HITLTask, HITLTaskStatus, HITLTaskType
from backend.app.models.onboarding import OnboardingApplication, ApplicationStatus
from backend.app.models.transaction import Transaction, TransactionStatus
from backend.app.models.fraud import FraudAlert, FraudAlertStatus
from backend.app.models.audit import AuditLog
from backend.app.models.user import User
from backend.app.mcp.client import mcp_client

def utc_now():
    return datetime.now(timezone.utc)

class HITLService:
    def list_tasks(
        self,
        db: Session,
        status_filter: Optional[str] = "pending",
        task_type_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        query = db.query(HITLTask)
        if status_filter and status_filter.lower() != "all":
            query = query.filter(HITLTask.status == status_filter.lower())
        if task_type_filter:
            query = query.filter(HITLTask.task_type == task_type_filter.lower())
        
        tasks = query.order_by(HITLTask.created_at.desc()).all()
        
        result = []
        for t in tasks:
            result.append({
                "id": t.id,
                "task_type": t.task_type.value if hasattr(t.task_type, "value") else str(t.task_type),
                "application_id": t.application_id,
                "transaction_id": t.transaction_id,
                "customer_id": t.customer_id,
                "trigger_reason": t.trigger_reason,
                "risk_score": t.risk_score,
                "confidence_score": t.confidence_score,
                "status": t.status.value if hasattr(t.status, "value") else str(t.status),
                "reviewer_id": t.reviewer_id,
                "review_notes": t.review_notes,
                "created_at": t.created_at.isoformat(),
                "updated_at": t.updated_at.isoformat()
            })
        return result

    def get_task_details(self, db: Session, task_id: str) -> Dict[str, Any]:
        task = db.query(HITLTask).filter(HITLTask.id == task_id).first()
        if not task:
            raise ValueError(f"HITL task '{task_id}' not found")
        
        context_data = {}
        try:
            context_data = eval(task.context_payload) if isinstance(task.context_payload, str) else task.context_payload
        except Exception:
            context_data = {"raw_payload": task.context_payload}

        return {
            "id": task.id,
            "task_type": task.task_type.value if hasattr(task.task_type, "value") else str(task.task_type),
            "application_id": task.application_id,
            "transaction_id": task.transaction_id,
            "customer_id": task.customer_id,
            "trigger_reason": task.trigger_reason,
            "risk_score": task.risk_score,
            "confidence_score": task.confidence_score,
            "status": task.status.value if hasattr(task.status, "value") else str(task.status),
            "reviewer_id": task.reviewer_id,
            "review_notes": task.review_notes,
            "context_payload": context_data,
            "created_at": task.created_at.isoformat(),
            "updated_at": task.updated_at.isoformat()
        }

    def process_decision(
        self,
        db: Session,
        admin_user: User,
        task_id: str,
        decision: str, # "approved", "rejected", "overridden"
        review_notes: str,
        override_risk_score: Optional[float] = None
    ) -> Dict[str, Any]:
        task = db.query(HITLTask).filter(HITLTask.id == task_id).first()
        if not task:
            raise ValueError(f"HITL task '{task_id}' not found")
        
        decision_lower = decision.lower()
        if decision_lower not in ["approved", "rejected", "overridden"]:
            raise ValueError("Decision must be one of: 'approved', 'rejected', 'overridden'")

        # Update HITL Task record
        task.status = HITLTaskStatus(decision_lower)
        task.reviewer_id = admin_user.id
        task.review_notes = review_notes
        if override_risk_score is not None:
            task.risk_score = override_risk_score
        task.updated_at = utc_now()

        account_details = None

        # Process Onboarding Application State Resumption
        if task.application_id:
            app = db.query(OnboardingApplication).filter(OnboardingApplication.id == task.application_id).first()
            if app:
                if decision_lower in ["approved", "overridden"]:
                    app.status = ApplicationStatus.APPROVED
                    # Invoke Core Banking account creation via MCP
                    account_res = mcp_client.execute_tool("create_bank_account", {
                        "customer_id": task.customer_id,
                        "account_type": "checking",
                        "initial_deposit": 250.0
                    })
                    account_details = account_res
                    app.agent_reasoning_log += f"\n[HITL Decision by {admin_user.full_name}] Approved & Account Provisioned: {account_res.get('account_number')}"
                else:
                    app.status = ApplicationStatus.REJECTED
                    app.agent_reasoning_log += f"\n[HITL Decision by {admin_user.full_name}] Application Rejected. Notes: {review_notes}"
                app.updated_at = utc_now()

        # Process Transaction & Fraud Alert State Resumption
        if task.transaction_id:
            tx = db.query(Transaction).filter(Transaction.id == task.transaction_id).first()
            if tx:
                tx.status = TransactionStatus.COMPLETED if decision_lower in ["approved", "overridden"] else TransactionStatus.BLOCKED
            alert = db.query(FraudAlert).filter(FraudAlert.transaction_id == task.transaction_id).first()
            if alert:
                alert.status = FraudAlertStatus.RESOLVED if decision_lower in ["approved", "overridden"] else FraudAlertStatus.CONFIRMED_FRAUD
                alert.analyst_notes = f"Decision: {decision_lower.upper()} by {admin_user.full_name}. Notes: {review_notes}"
                alert.assigned_admin_id = admin_user.id

        # Write to immutable AuditLog
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            event_type="HITL_DECISION_PROCESSED",
            user_id=admin_user.id,
            action_details=json.dumps({
                "task_id": task_id,
                "decision": decision_lower,
                "review_notes": review_notes,
                "reviewer_email": admin_user.email,
                "application_id": task.application_id,
                "transaction_id": task.transaction_id,
                "account_details": account_details
            })
        )
        db.add(audit_log)
        db.commit()
        db.refresh(task)

        return {
            "status": "success",
            "task_id": task_id,
            "decision": decision_lower,
            "reviewer": admin_user.full_name,
            "account_details": account_details
        }

hitl_service = HITLService()
