import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session

from backend.app.core.database import SessionLocal, engine, Base
from backend.app.core.config import settings
from backend.app.core.security import get_password_hash
import backend.app.models
from backend.app.models.user import User, UserRole
from backend.app.models.customer import CustomerProfile, KYCStatus
from backend.app.models.onboarding import OnboardingApplication, ApplicationStatus
from backend.app.models.transaction import Transaction, TransactionStatus
from backend.app.models.fraud import FraudAlert, FraudSeverity, FraudAlertStatus
from backend.app.models.hitl import HITLTask, HITLTaskStatus, HITLTaskType
from backend.app.models.audit import AuditLog
from backend.app.rag.ingest import ingest_all_documents

def utc_now():
    return datetime.now(timezone.utc)

def seed_database():
    """Populates SQLite database with rich enterprise mock data for demonstration."""
    print("[Seed Engine] Starting database initialization & seeding...")
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    try:
        # 1. Seed Users (Admin, Analyst, Customers)
        admin = db.query(User).filter(User.email == settings.DEFAULT_ADMIN_EMAIL).first()
        if not admin:
            admin = User(
                id=str(uuid.uuid4()),
                email=settings.DEFAULT_ADMIN_EMAIL,
                password_hash=get_password_hash(settings.DEFAULT_ADMIN_PASSWORD),
                full_name="Compliance Admin",
                role=UserRole.ADMIN,
                is_active=True
            )
            db.add(admin)

        analyst = db.query(User).filter(User.email == "analyst@abcbank.com").first()
        if not analyst:
            analyst = User(
                id=str(uuid.uuid4()),
                email="analyst@abcbank.com",
                password_hash=get_password_hash("Analyst123!"),
                full_name="Risk Officer Sarah",
                role=UserRole.ADMIN,
                is_active=True
            )
            db.add(analyst)

        cust_user1 = db.query(User).filter(User.email == settings.DEFAULT_USER_EMAIL).first()
        if not cust_user1:
            cust_user1 = User(
                id=str(uuid.uuid4()),
                email=settings.DEFAULT_USER_EMAIL,
                password_hash=get_password_hash(settings.DEFAULT_USER_PASSWORD),
                full_name="John Enterprise Doe",
                role=UserRole.USER,
                is_active=True
            )
            db.add(cust_user1)

        cust_user2 = db.query(User).filter(User.email == "alice.smith@example.com").first()
        if not cust_user2:
            cust_user2 = User(
                id=str(uuid.uuid4()),
                email="alice.smith@example.com",
                password_hash=get_password_hash("Customer123!"),
                full_name="Alice Smith",
                role=UserRole.USER,
                is_active=True
            )
            db.add(cust_user2)

        db.commit()

        # 2. Seed Customer Profiles
        cp1 = db.query(CustomerProfile).filter(CustomerProfile.user_id == cust_user1.id).first()
        if not cp1:
            cp1 = CustomerProfile(
                id="CUST-1001",
                user_id=cust_user1.id,
                phone_number="+1-555-0199",
                address="742 Evergreen Terrace, Springfield",
                risk_segment="low",
                kyc_status=KYCStatus.VERIFIED
            )
            db.add(cp1)

        cp2 = db.query(CustomerProfile).filter(CustomerProfile.user_id == cust_user2.id).first()
        if not cp2:
            cp2 = CustomerProfile(
                id="CUST-1002",
                user_id=cust_user2.id,
                phone_number="+1-555-0288",
                address="100 Wall Street, New York, NY",
                risk_segment="medium",
                kyc_status=KYCStatus.IN_PROGRESS
            )
            db.add(cp2)

        db.commit()

        # 3. Seed Onboarding Applications
        app1 = db.query(OnboardingApplication).filter(OnboardingApplication.id == "APP-1001").first()
        if not app1:
            app1 = OnboardingApplication(
                id="APP-1001",
                customer_id=cp1.id,
                status=ApplicationStatus.APPROVED,
                risk_score=8.5,
                confidence_score=96.0,
                recommended_product="Gold Preferred Checking",
                agent_reasoning_log="[Router] Onboarding -> [Worker] OCR 96% -> [Supervisor] Reflection Passed -> Provisioned Account ACCT-88991122",
                step_history="ROUTER -> WORKER -> REFLECTION -> PROVISIONING -> END"
            )
            db.add(app1)

        app2 = db.query(OnboardingApplication).filter(OnboardingApplication.id == "APP-1002").first()
        if not app2:
            app2 = OnboardingApplication(
                id="APP-1002",
                customer_id=cp2.id,
                status=ApplicationStatus.HITL_REQUIRED,
                risk_score=35.0,
                confidence_score=72.0,
                recommended_product="Standard Checking",
                agent_reasoning_log="[Router] Onboarding -> [Worker] Low OCR confidence (72%) -> [Supervisor] Escalate to HITL",
                step_history="ROUTER -> WORKER -> REFLECTION -> HITL_ESCALATION"
            )
            db.add(app2)

        db.commit()

        # 4. Seed HITL Queue Tasks
        hitl1 = db.query(HITLTask).filter(HITLTask.id == "HITL-TASK-1002").first()
        if not hitl1:
            hitl1 = HITLTask(
                id="HITL-TASK-1002",
                task_type=HITLTaskType.ONBOARDING_APPROVAL,
                application_id="APP-1002",
                customer_id=cp2.id,
                trigger_reason="OCR Confidence (72.0%) below required 85% threshold",
                risk_score=35.0,
                confidence_score=72.0,
                context_payload=str({
                    "customer_name": "Alice Smith",
                    "document_type": "passport",
                    "document_number": "P99988811100",
                    "ocr_confidence": 72.0,
                    "aml_match": False
                }),
                status=HITLTaskStatus.PENDING
            )
            db.add(hitl1)

        db.commit()

        # 5. Seed Transactions & Fraud Alerts
        tx1 = db.query(Transaction).filter(Transaction.id == "TX-9001").first()
        if not tx1:
            tx1 = Transaction(
                id="TX-9001",
                customer_id=cp1.id,
                amount=150.00,
                currency="USD",
                merchant_name="Starbucks Store #102",
                location="Springfield, USA",
                status=TransactionStatus.COMPLETED,
                ip_address="192.168.1.1",
                device_fingerprint="DEV-APPLE-IPHONE15"
            )
            db.add(tx1)

        tx2 = db.query(Transaction).filter(Transaction.id == "TX-9002").first()
        if not tx2:
            tx2 = Transaction(
                id="TX-9002",
                customer_id=cp1.id,
                amount=9500.00,
                currency="USD",
                merchant_name="Crypto Luxury Exchange",
                location="Lagos, Nigeria",
                status=TransactionStatus.FLAGGED,
                ip_address="41.203.77.12",
                device_fingerprint="DEV-UNKNOWN-LINUX"
            )
            db.add(tx2)

        db.commit()

        alert1 = db.query(FraudAlert).filter(FraudAlert.id == "ALERT-9002").first()
        if not alert1:
            alert1 = FraudAlert(
                id="ALERT-9002",
                transaction_id=tx2.id,
                customer_id=cp1.id,
                fraud_type="Impossible Travel & VPN Proxy",
                risk_score=88.5,
                severity=FraudSeverity.HIGH,
                ai_reasoning="Impossible travel velocity (Springfield -> Lagos in 5 mins), Anonymous VPN proxy IP.",
                status=FraudAlertStatus.NEW
            )
            db.add(alert1)

        # 6. Seed Audit Logs
        audit1 = db.query(AuditLog).filter(AuditLog.id == "AUDIT-1001").first()
        if not audit1:
            audit1 = AuditLog(
                id="AUDIT-1001",
                event_type="SYSTEM_SEED_INITIALIZATION",
                user_id=admin.id,
                action_details="Enterprise demo dataset successfully seeded into SQLite."
            )
            db.add(audit1)

        db.commit()
        print("[Seed Engine] Seeding completed successfully.")

    except Exception as e:
        db.rollback()
        print(f"[Seed Engine] ERROR during seeding: {e}")
        raise
    finally:
        db.close()

    # 7. Seed RAG Vector Ingestion Pipeline
    print("[Seed Engine] Running RAG ingestion pipeline...")
    ingest_all_documents()
    print("[Seed Engine] RAG ingestion completed.")

if __name__ == "__main__":
    seed_database()
