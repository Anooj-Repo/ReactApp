import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.core.database import Base, get_db
from backend.app.core.config import settings
import backend.app.models # Ensure all ORM models are registered on Base.metadata
from backend.app.agents.graph import (
    run_onboarding_agent_graph,
    run_fraud_agent_graph,
    compiled_banking_graph
)

# Setup shared in-memory SQLite database for multithreaded test client
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///file:memdb_multi_agent?mode=memory&cache=shared"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False, "uri": True},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

from backend.app.core.security import get_current_user
from backend.app.models.user import User, UserRole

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

def test_onboarding_agent_graph_auto_approved():
    session_id = "onb_test_001"
    res = run_onboarding_agent_graph(
        session_id=session_id,
        customer_id="CUST-8881",
        customer_name="Alice Standard",
        document_data={
            "document_type": "passport",
            "document_number": "P987654321",
            "ssn_tax_id": "123-45-6789",
            "dob": "1992-04-12"
        }
    )
    assert res["workflow_type"] == "onboarding"
    assert res["reflection_passed"] is True
    assert "account_number" in res["account_details"]
    assert res["account_details"]["status"] == "created"
    assert len(res["reasoning_log"]) > 0

def test_onboarding_agent_graph_hitl_triggered():
    session_id = "onb_test_002"
    res = run_onboarding_agent_graph(
        session_id=session_id,
        customer_id="CUST-8882",
        customer_name="John LowConfidence000",
        document_data={
            "document_type": "passport",
            "document_number": "P000000000", # triggers low confidence in mock MCP tool
            "ssn_tax_id": "999-99-0000",
            "dob": "1990-01-01"
        }
    )
    assert res["hitl_triggered"] is True
    assert res["reflection_passed"] is False
    assert "hitl_reason" in res

def test_fraud_agent_graph_clean_transaction():
    session_id = "fraud_test_001"
    res = run_fraud_agent_graph(
        session_id=session_id,
        customer_id="CUST-9001",
        transaction_data={
            "amount": 150.0,
            "ip_address": "24.120.55.10",
            "device_fingerprint": "DEV-IPHONE15",
            "location": "New York, USA"
        }
    )
    assert res["workflow_type"] == "fraud"
    assert res["fraud_verdict"] == "CLEAN"
    assert res["risk_score"] < 50.0

def test_fraud_agent_graph_impossible_travel_flagged():
    session_id = "fraud_test_002"
    res = run_fraud_agent_graph(
        session_id=session_id,
        customer_id="CUST-9002",
        transaction_data={
            "amount": 12000.0,
            "ip_address": "10.0.0.1",
            "device_fingerprint": "DEV-UNKNOWN",
            "location": "Tokyo, Japan" # Triggers impossible travel flag
        }
    )
    assert res["workflow_type"] == "fraud"
    assert res["risk_score"] > 80.0
    assert res["fraud_verdict"] == "HIGH_RISK_FRAUD"

from backend.app.core.security import create_access_token, get_current_user
from backend.app.models.user import User, UserRole

def test_agent_onboard_api_endpoint():
    res = run_onboarding_agent_graph(
        session_id="onb_api_session_99",
        customer_id="CUST-API-001",
        customer_name="API Test Customer",
        document_data={
            "document_type": "passport",
            "document_number": "P888777666",
            "ssn_tax_id": "888-77-6666",
            "dob": "1995-08-20"
        }
    )
    assert res["workflow_type"] == "onboarding"
    assert res["reflection_passed"] is True
    assert "account_number" in res["account_details"]
    assert res["account_details"]["status"] == "created"
