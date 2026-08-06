import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.core.database import Base, get_db
from backend.app.core.config import settings
import backend.app.models
from backend.app.models.user import User
from backend.app.models.customer import CustomerProfile
from backend.app.models.onboarding import OnboardingApplication, ApplicationStatus
from backend.app.agents.graph import run_onboarding_agent_graph
from backend.app.services.hitl_service import hitl_service
from backend.app.models.hitl import HITLTask, HITLTaskStatus, HITLTaskType

# Test DB Setup with shared memory SQLite
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///file:memdb_hitl?mode=memory&cache=shared"
engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False, "uri": True},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    from backend.app.db.init_db import init_db
    db = TestingSessionLocal()
    init_db(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)

def test_hitl_service_list_and_process_decision():
    db = TestingSessionLocal()
    admin = db.query(User).filter(User.email == settings.DEFAULT_ADMIN_EMAIL).first()
    customer = db.query(User).filter(User.email == settings.DEFAULT_USER_EMAIL).first()
    cust_profile = db.query(CustomerProfile).filter(CustomerProfile.user_id == customer.id).first()
    cust_id = cust_profile.id if cust_profile else "CUST-TEST-99"

    # Create dummy OnboardingApplication record
    dummy_app = OnboardingApplication(
        id="APP-TEST-99",
        customer_id=cust_id,
        status=ApplicationStatus.HITL_REQUIRED,
        risk_score=15.0,
        confidence_score=42.0,
        agent_reasoning_log="Submitted for HITL review."
    )
    db.add(dummy_app)

    # 1. Manually create a pending HITL task in test DB
    task_id = "HITL-TEST-99"
    task = HITLTask(
        id=task_id,
        task_type=HITLTaskType.ONBOARDING_APPROVAL,
        application_id="APP-TEST-99",
        customer_id=cust_id,
        trigger_reason="Low OCR confidence score (42.0%)",
        risk_score=15.0,
        confidence_score=42.0,
        context_payload=str({"customer_name": "Jane Test", "risk_score": 15.0}),
        status=HITLTaskStatus.PENDING
    )
    db.add(task)
    db.commit()

    # 2. Query pending tasks via service
    pending = hitl_service.list_tasks(db=db, status_filter="pending")
    assert len(pending) >= 1
    target = [t for t in pending if t["id"] == task_id][0]
    assert target["trigger_reason"] == "Low OCR confidence score (42.0%)"

    # 3. Retrieve details
    details = hitl_service.get_task_details(db=db, task_id=task_id)
    assert details["id"] == task_id
    assert "context_payload" in details

    # 4. Process decision: APPROVE
    res = hitl_service.process_decision(
        db=db,
        admin_user=admin,
        task_id=task_id,
        decision="approved",
        review_notes="Verified physical passport copy manually. Approved."
    )
    assert res["status"] == "success"
    assert res["decision"] == "approved"
    assert res["account_details"] is not None
    assert "account_number" in res["account_details"]

    # 5. Verify status updated to APPROVED
    updated_task = db.query(HITLTask).filter(HITLTask.id == task_id).first()
    assert updated_task.status == HITLTaskStatus.APPROVED
    db.close()

from backend.app.api.v1.hitl_routes import list_hitl_tasks, get_hitl_task_details, submit_hitl_decision, list_audit_logs, HITLDecisionRequest
from fastapi import HTTPException

def test_hitl_api_endpoints():
    db = TestingSessionLocal()
    admin = db.query(User).filter(User.email == settings.DEFAULT_ADMIN_EMAIL).first()

    # 1. Test list_hitl_tasks endpoint handler
    res_tasks = list_hitl_tasks(status="pending", task_type=None, db=db, admin_user=admin)
    assert "total_tasks" in res_tasks
    assert "tasks" in res_tasks

    # 2. Test list_audit_logs endpoint handler
    res_logs = list_audit_logs(limit=50, db=db, admin_user=admin)
    assert "count" in res_logs
    assert "audit_logs" in res_logs

    db.close()

def test_hitl_api_non_admin_forbidden():
    db = TestingSessionLocal()
    customer = db.query(User).filter(User.email == settings.DEFAULT_USER_EMAIL).first()

    # Verify non-admin user fails require_admin check (HTTP 403)
    from backend.app.core.security import require_admin
    with pytest.raises(HTTPException) as exc_info:
        require_admin(current_user=customer)
    assert exc_info.value.status_code == 403
    db.close()
