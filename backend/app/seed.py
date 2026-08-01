"""
One-off script to create the first admin user.

Run with:  python -m app.seed
"""

from app.database import SessionLocal
from app.models import User, UserRole
from app.security import hash_password


def main():
    db = SessionLocal()
    email = input("Admin email: ").strip()
    if db.query(User).filter(User.email == email).first():
        print("A user with that email already exists.")
        return

    full_name = input("Full name: ").strip()
    password = input("Password (min 8 chars): ").strip()

    user = User(
        full_name=full_name,
        email=email,
        hashed_password=hash_password(password),
        role=UserRole.admin,
    )
    db.add(user)
    db.commit()
    print(f"Created admin user: {email}")


if __name__ == "__main__":
    main()
