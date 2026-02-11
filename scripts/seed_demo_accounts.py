import os
import uuid

from app.auth import hash_password
from db.database import Base, SessionLocal, engine
from db.models import Account, User


def _create_user_account(db, name, email, password):
    if db.query(Account).filter(Account.email == email).first():
        return
    user = User(external_id=str(uuid.uuid4()), name=name)
    db.add(user)
    db.flush()
    account = Account(
        email=email,
        password_hash=hash_password(password),
        role="user",
        user_id=user.id,
    )
    db.add(account)


def _create_staff_account(db, role, email, password):
    if db.query(Account).filter(Account.email == email).first():
        return
    account = Account(
        email=email,
        password_hash=hash_password(password),
        role=role,
        user_id=None,
    )
    db.add(account)


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        user_password = os.getenv("DEMO_USER_PASSWORD", "DemoUser@123")
        doctor_password = os.getenv("DEMO_DOCTOR_PASSWORD", "DemoDoctor@123")
        admin_password = os.getenv("DEMO_ADMIN_PASSWORD", "DemoAdmin@123")

        _create_user_account(db, "Demo User", "demo.user@nutriguide.app", user_password)
        _create_staff_account(db, "doctor", "demo.doctor@nutriguide.app", doctor_password)
        _create_staff_account(db, "admin", "demo.admin@nutriguide.app", admin_password)

        db.commit()
        print("Demo accounts are ready.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
