import uuid
from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.user import User
from backend.app.models.onboarding import OnboardingApplication, ApplicationStatus
from backend.app.models.transaction import Transaction, TransactionStatus
from backend.app.models.fraud import FraudAlert, FraudSeverity, FraudAlertStatus
from backend.app.models.hitl import HITLTask, HITLTaskStatus, HITLTaskType
from backend.app.agents.graph import run_onboarding_agent_graph, run_fraud_agent_graph

router = APIRouter(prefix="/agents", tags=["Multi-Agent Engine (LangGraph)"])

class OnboardRequest(BaseModel):
    customer_name: str = Field(..., min_length=2, description="Full legal customer name")
    document_type: str = Field(..., description="Document type: passport, drivers_license, national_id")
    document_number: str = Field(..., description="Document serial number")
    ssn_tax_id: str = Field(..., description="SSN or Tax ID")
    dob: str = Field(..., description="Date of birth YYYY-MM-DD")

class FraudCheckRequest(BaseModel):
    customer_id: str = Field(..., description="Customer ID")
    amount: float = Field(..., gt=0.0, description="Transaction amount")
    currency: Optional[str] = Field("USD", description="Currency code")
    location: str = Field(..., description="Transaction location e.g. 'New York, USA'")
    ip_address: str = Field(..., description="IP Address")
    device_fingerprint: str = Field(..., description="Device fingerprint")

from backend.app.models.customer import CustomerProfile, KYCStatus

@router.post("/onboard")
def execute_onboarding_agent(
    payload: OnboardRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Triggers the Onboarding Multi-Agent Graph (Router -> Worker -> Reflection -> Account Creation / HITL)."""
    session_id = f"onb_session_{uuid.uuid4().hex[:8]}"
    customer_id = f"CUST-{uuid.uuid4().hex[:6].upper()}"

    # Ensure CustomerProfile exists for foreign key integrity
    cust_profile = db.query(CustomerProfile).filter(CustomerProfile.user_id == current_user.id).first()
    if not cust_profile:
        cust_profile = CustomerProfile(
            id=customer_id,
            user_id=current_user.id,
            phone_number="+1-555-0100",
            address="100 Enterprise Way",
            risk_segment="low",
            kyc_status=KYCStatus.IN_PROGRESS
        )
        db.add(cust_profile)
        db.commit()
    else:
        customer_id = cust_profile.id

    doc_data = {
        "document_type": payload.document_type,
        "document_number": payload.document_number,
        "full_name": payload.customer_name,
        "ssn_tax_id": payload.ssn_tax_id,
        "dob": payload.dob
    }

    final_state = run_onboarding_agent_graph(
        session_id=session_id,
        customer_id=customer_id,
        customer_name=payload.customer_name,
        document_data=doc_data
    )

    # Save Application record in SQLite
    app_status = ApplicationStatus.APPROVED if final_state.get("account_details") else (
        ApplicationStatus.HITL_REQUIRED if final_state.get("hitl_triggered") else ApplicationStatus.REJECTED
    )
    
    application_id = f"APP-{uuid.uuid4().hex[:6].upper()}"
    app_record = OnboardingApplication(
        id=application_id,
        customer_id=customer_id,
        status=app_status,
        risk_score=final_state.get("risk_score", 0.0),
        confidence_score=final_state.get("confidence_score", 100.0),
        recommended_product=final_state.get("recommended_product"),
        agent_reasoning_log="\n".join(final_state.get("reasoning_log", []))
    )
    db.add(app_record)
    db.commit()

    # If HITL was triggered, record HITLTask in SQLite
    if final_state.get("hitl_triggered"):
        hitl_task = HITLTask(
            id=f"HITL-{uuid.uuid4().hex[:6].upper()}",
            task_type=HITLTaskType.ONBOARDING_APPROVAL,
            application_id=application_id,
            customer_id=customer_id,
            trigger_reason=final_state.get("hitl_reason", "Low confidence or high risk score"),
            risk_score=final_state.get("risk_score", 0.0),
            confidence_score=final_state.get("confidence_score", 0.0),
            context_payload=str(final_state),
            status=HITLTaskStatus.PENDING
        )
        db.add(hitl_task)
        db.commit()

    return {
        "status": "success",
        "session_id": session_id,
        "application_id": application_id,
        "customer_id": customer_id,
        "final_state": final_state
    }

@router.post("/fraud-check")
def execute_fraud_check_agent(
    payload: FraudCheckRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Triggers the Real-Time Fraud Intelligence Multi-Agent Graph."""
    session_id = f"fraud_session_{uuid.uuid4().hex[:8]}"

    # Ensure CustomerProfile exists for foreign key integrity
    cust_profile = db.query(CustomerProfile).filter(CustomerProfile.id == payload.customer_id).first()
    if not cust_profile:
        cust_profile = CustomerProfile(
            id=payload.customer_id,
            user_id=current_user.id,
            phone_number="+1-555-0100",
            address="100 Enterprise Way",
            risk_segment="low",
            kyc_status=KYCStatus.VERIFIED
        )
        db.add(cust_profile)
        db.commit()

    tx_data = {
        "amount": payload.amount,
        "currency": payload.currency,
        "location": payload.location,
        "ip_address": payload.ip_address,
        "device_fingerprint": payload.device_fingerprint
    }

    final_state = run_fraud_agent_graph(
        session_id=session_id,
        customer_id=payload.customer_id,
        transaction_data=tx_data
    )

    # Record transaction & alert if flagged
    tx_id = f"TX-{uuid.uuid4().hex[:6].upper()}"
    tx_status = TransactionStatus.FLAGGED if final_state.get("risk_score", 0) > 50.0 else TransactionStatus.COMPLETED

    tx_record = Transaction(
        id=tx_id,
        customer_id=payload.customer_id,
        amount=payload.amount,
        currency=payload.currency or "USD",
        location=payload.location,
        ip_address=payload.ip_address,
        device_fingerprint=payload.device_fingerprint,
        risk_score=final_state.get("risk_score", 0.0),
        status=tx_status
    )
    db.add(tx_record)
    db.commit()

    if final_state.get("risk_score", 0) > 50.0:
        alert = FraudAlert(
            id=f"ALT-{uuid.uuid4().hex[:6].upper()}",
            transaction_id=tx_id,
            customer_id=payload.customer_id,
            fraud_type="Impossible Travel / Device Anomaly",
            severity=FraudSeverity.HIGH if final_state.get("risk_score", 0) > 80.0 else FraudSeverity.MEDIUM,
            status=FraudAlertStatus.NEW,
            risk_score=final_state.get("risk_score", 0.0),
            ai_reasoning="\n".join(final_state.get("reasoning_log", []))
        )
        db.add(alert)
        db.commit()

    return {
        "status": "success",
        "session_id": session_id,
        "transaction_id": tx_id,
        "final_state": final_state
    }
