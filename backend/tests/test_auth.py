import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.main import app
from backend.app.core.database import Base, get_db
from backend.app.core.config import settings

from sqlalchemy.pool import StaticPool

# Setup in-memory SQLite database for testing (with StaticPool for shared memory across threads/sessions)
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
    # Seed default users into test DB
    from backend.app.db.init_db import init_db
    db = TestingSessionLocal()
    init_db(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_default_admin_login():
    response = client.post("/api/v1/auth/login", json={
        "email": settings.DEFAULT_ADMIN_EMAIL,
        "password": settings.DEFAULT_ADMIN_PASSWORD
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["role"] == "admin"

def test_default_user_login():
    response = client.post("/api/v1/auth/login", json={
        "email": settings.DEFAULT_USER_EMAIL,
        "password": settings.DEFAULT_USER_PASSWORD
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["role"] == "user"

def test_user_registration():
    response = client.post("/api/v1/auth/register", json={
        "email": "newuser@abcbank.com",
        "password": "NewUserPassword123!",
        "full_name": "New Test User"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["user"]["email"] == "newuser@abcbank.com"
    assert data["user"]["role"] == "user"

def test_get_me():
    # Login first
    login_resp = client.post("/api/v1/auth/login", json={
        "email": settings.DEFAULT_USER_EMAIL,
        "password": settings.DEFAULT_USER_PASSWORD
    })
    token = login_resp.json()["access_token"]

    # Request /me
    me_resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == settings.DEFAULT_USER_EMAIL

def test_admin_create_analyst():
    # Login as admin
    login_resp = client.post("/api/v1/auth/login", json={
        "email": settings.DEFAULT_ADMIN_EMAIL,
        "password": settings.DEFAULT_ADMIN_PASSWORD
    })
    admin_token = login_resp.json()["access_token"]

    # Create new analyst
    create_resp = client.post(
        "/api/v1/auth/admin/create-user",
        json={
            "email": "analyst2@abcbank.com",
            "password": "AnalystPassword123!",
            "full_name": "Risk Analyst Two",
            "role": "admin"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert create_resp.status_code == 201
    assert create_resp.json()["role"] == "admin"

def test_user_cannot_access_admin_endpoint():
    # Login as normal user
    login_resp = client.post("/api/v1/auth/login", json={
        "email": settings.DEFAULT_USER_EMAIL,
        "password": settings.DEFAULT_USER_PASSWORD
    })
    user_token = login_resp.json()["access_token"]

    # Attempt to create user via admin endpoint
    create_resp = client.post(
        "/api/v1/auth/admin/create-user",
        json={
            "email": "hacker@abcbank.com",
            "password": "HackerPassword123!",
            "full_name": "Hacker",
            "role": "admin"
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert create_resp.status_code == 403
    assert "Access denied" in create_resp.json()["detail"]
