import uuid
from sqlalchemy.orm import Session
from backend.app.core.config import settings
from backend.app.core.database import engine, Base, SessionLocal
from backend.app.core.security import get_password_hash
import backend.app.models # Register all models on Base.metadata
from backend.app.models.user import User, UserRole
from backend.app.models.customer import CustomerProfile, KYCStatus

def init_db(db: Session) -> None:
    # Create all tables using session's bind
    bind_engine = db.get_bind()
    Base.metadata.create_all(bind=bind_engine)

    # Check if default admin exists
    admin_user = db.query(User).filter(User.email == settings.DEFAULT_ADMIN_EMAIL).first()
    if not admin_user:
        admin_id = str(uuid.uuid4())
        admin_user = User(
            id=admin_id,
            email=settings.DEFAULT_ADMIN_EMAIL,
            password_hash=get_password_hash(settings.DEFAULT_ADMIN_PASSWORD),
            full_name=settings.DEFAULT_ADMIN_NAME,
            role=UserRole.ADMIN,
            is_active=True
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        print(f"[Init DB] Created default admin: {settings.DEFAULT_ADMIN_EMAIL}")

    # Check if default customer user exists
    customer_user = db.query(User).filter(User.email == settings.DEFAULT_USER_EMAIL).first()
    if not customer_user:
        cust_user_id = str(uuid.uuid4())
        customer_user = User(
            id=cust_user_id,
            email=settings.DEFAULT_USER_EMAIL,
            password_hash=get_password_hash(settings.DEFAULT_USER_PASSWORD),
            full_name=settings.DEFAULT_USER_NAME,
            role=UserRole.USER,
            is_active=True
        )
        db.add(customer_user)
        db.commit()
        db.refresh(customer_user)

        # Create associated customer profile
        profile = CustomerProfile(
            id=str(uuid.uuid4()),
            user_id=cust_user_id,
            phone_number="+1-555-0199",
            address="742 Evergreen Terrace, Springfield",
            risk_segment="low",
            kyc_status=KYCStatus.VERIFIED
        )
        db.add(profile)
        db.commit()
        print(f"[Init DB] Created default customer: {settings.DEFAULT_USER_EMAIL}")

if __name__ == "__main__":
    db = SessionLocal()
    init_db(db)
    db.close()
