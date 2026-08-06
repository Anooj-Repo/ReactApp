import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.core.database import Base, get_db
from backend.app.rag.ingest import ingest_all_documents
from backend.app.rag.vector_store import vector_store
from backend.app.rag.retriever import query_rag_knowledge
from backend.app.memory.short_term import short_term_memory
from backend.app.memory.long_term import long_term_memory

# Test DB Setup
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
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
    # Ingest RAG documents into vector store
    ingest_all_documents()
    yield
    Base.metadata.drop_all(bind=engine)

def test_rag_document_ingestion():
    assert len(vector_store.chunks) > 0
    doc_types = {chunk.metadata.get("doc_type") for chunk in vector_store.chunks}
    assert "policy" in doc_types
    assert "sow" in doc_types
    assert "product_catalog" in doc_types

def test_rag_policy_query_retrieval():
    res = query_rag_knowledge(user_query="What is the minimum OCR confidence required for CIP?", doc_type_filter="policy")
    assert res["chunks_retrieved"] > 0
    assert len(res["sources"]) > 0
    assert res["sources"][0]["document_type"] == "policy"
    assert "85.0%" in res["context"] or "OCR" in res["context"]

def test_rag_sow_query_retrieval():
    res = query_rag_knowledge(user_query="What is the onboarding SLA turnaround time performance metric?", doc_type_filter="sow")
    assert res["chunks_retrieved"] > 0
    assert res["sources"][0]["document_type"] == "sow"
    assert "60 seconds" in res["context"] or "Turnaround" in res["context"] or "SLA" in res["context"]

def test_rag_query_api_endpoint():
    response = client.post("/api/v1/rag/query", json={
        "query": "Which banking product yields 4.85% APY?",
        "doc_type": "product_catalog"
    })
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "sources" in data
    assert len(data["sources"]) > 0

def test_short_term_memory():
    session_id = "test_session_123"
    short_term_memory.add_turn(session_id, "user", "I want to open a high yield savings account.")
    short_term_memory.add_turn(session_id, "agent", "Sure! I can recommend the ABC High-Yield Premium Savings account.")
    
    history = short_term_memory.get_history(session_id)
    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "agent"

def test_long_term_memory():
    db = TestingSessionLocal()
    customer_id = "cust_test_99"
    long_term_memory.add_memory(
        db=db,
        customer_id=customer_id,
        memory_type="onboarding_attempt",
        content="Previous application approved with risk score 12.5"
    )
    
    memories = long_term_memory.get_customer_memories(db=db, customer_id=customer_id)
    assert len(memories) == 1
    assert memories[0]["memory_type"] == "onboarding_attempt"
    assert "risk score 12.5" in memories[0]["content"]
    db.close()
