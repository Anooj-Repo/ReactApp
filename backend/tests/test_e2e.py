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
from backend.app.models.hitl import HITLTask, HITLTaskStatus, HITLTaskType

from backend.app.agents.graph import run_onboarding_agent_graph, run_fraud_agent_graph
from backend.app.services.hitl_service import hitl_service
from backend.app.rag.retriever import query_rag_knowledge
from backend.app.mcp.client import mcp_client

# Test DB Setup with shared memory SQLite
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///file:memdb_e2e?mode=memory&cache=shared"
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

def test_full_e2e_enterprise_banking_pipeline():
    """Validates full end-to-end integration across Auth, MCP, RAG, LangGraph Multi-Agent, HITL, and Audit."""
    
    # 1. Verify Auth & Default Admin Creation
    db = TestingSessionLocal()
    admin = db.query(User).filter(User.email == settings.DEFAULT_ADMIN_EMAIL).first()
    customer = db.query(User).filter(User.email == settings.DEFAULT_USER_EMAIL).first()
    assert admin is not None
    assert customer is not None
    assert admin.role.value == "admin"

    # 2. Verify MCP Tools Execution
    ocr_res = mcp_client.execute_tool("verify_government_id", {
        "full_name": "John Enterprise Doe",
        "document_type": "passport",
        "document_number": "P123456789",
        "dob": "1990-05-15"
    })
    assert ocr_res["status"] == "success"
    assert ocr_res["verified"] is True
    assert ocr_res["confidence_score"] == 98.5

    aml_res = mcp_client.execute_tool("screen_aml_sanctions", {
        "full_name": "John Enterprise Doe",
        "country": "USA",
        "dob": "1990-05-15"
    })
    assert aml_res["status"] == "clear"
    assert aml_res["is_sanctioned"] is False
    assert aml_res["is_pep"] is False

    # 3. Verify RAG Policy Retrieval
    rag_res = query_rag_knowledge(user_query="What is the maximum daily transaction limit for retail accounts?")
    assert "answer" in rag_res
    assert len(rag_res["sources"]) > 0

    # 4. Verify LangGraph Multi-Agent Onboarding Execution (Clean Auto-Approved)
    onboard_res = run_onboarding_agent_graph(
        session_id="e2e_session_clean",
        customer_id="CUST-E2E-001",
        customer_name="John Enterprise Doe",
        document_data={
            "document_type": "passport",
            "document_number": "P123456789",
            "ssn_tax_id": "999-00-1111",
            "dob": "1990-05-15"
        }
    )
    assert onboard_res["workflow_type"] == "onboarding"
    assert onboard_res["reflection_passed"] is True
    assert onboard_res["risk_score"] < 25.0
    assert "account_number" in onboard_res["account_details"]

    # 5. Verify LangGraph Multi-Agent Real-Time Fraud Detection (High-Risk Velocity Spike)
    fraud_res = run_fraud_agent_graph(
        session_id="e2e_session_fraud",
        customer_id="CUST-E2E-001",
        transaction_data={
            "amount": 9500.00,
            "currency": "USD",
            "merchant_name": "Crypto Exchange",
            "location": "London, UK",
            "ip_address": "41.203.77.12",
            "device_id": "DEV-UNKNOWN-LINUX"
        }
    )
    assert fraud_res["workflow_type"] == "fraud"
    assert fraud_res["risk_score"] >= 80.0
    assert fraud_res["fraud_verdict"] == "HIGH_RISK_FRAUD"

    # 6. Verify HITL Escalation & Decision Processing
    cust_profile = db.query(CustomerProfile).filter(CustomerProfile.user_id == customer.id).first()
    cust_id = cust_profile.id if cust_profile else "CUST-E2E-001"

    dummy_app = OnboardingApplication(
        id="APP-E2E-99",
        customer_id=cust_id,
        status=ApplicationStatus.HITL_REQUIRED,
        risk_score=28.0,
        confidence_score=78.0,
        agent_reasoning_log="Escalated for human review."
    )
    db.add(dummy_app)

    task_id = "HITL-E2E-TASK-1"
    hitl_task = HITLTask(
        id=task_id,
        task_type=HITLTaskType.ONBOARDING_APPROVAL,
        application_id="APP-E2E-99",
        customer_id=cust_id,
        trigger_reason="OCR Confidence (78%) below required 85%",
        risk_score=28.0,
        confidence_score=78.0,
        context_payload=str({"customer_name": "Jane E2E"}),
        status=HITLTaskStatus.PENDING
    )
    db.add(hitl_task)
    db.commit()

    # Process Admin Decision -> Approve
    decision_res = hitl_service.process_decision(
        db=db,
        admin_user=admin,
        task_id=task_id,
        decision="approved",
        review_notes="Manual passport inspection passed. Approved."
    )
    assert decision_res["status"] == "success"
    assert decision_res["decision"] == "approved"
    assert "account_number" in decision_res["account_details"]

    db.close()
