"""Creates the first admin user (because only an admin can create admins).
Run once:  python create_admin.py
"""
from getpass import getpass

from email_validator import validate_email, EmailNotValidError

import models
from database import SessionLocal
from enums import Role
from security import hash_password


def main():
    db = SessionLocal()
    try:
        username = input("Admin username: ").strip()
        existing = db.query(models.User).filter(models.User.username == username).first()
        if existing:
            existing.role = Role.admin.value
            db.commit()
            print(f"'{username}' already existed - now they are admin.")
            return
        name = input("Full name: ").strip()
        while True:  # the API later checks emails strictly, so check here too
            email = input("Email (for example admin@example.com): ").strip()
            try:
                validate_email(email, check_deliverability=False)
                break
            except EmailNotValidError as e:
                print(f"Not a valid email: {e}")
        password = getpass("Password (hidden while typing): ")
        db.add(models.User(name=name, username=username, email=email,
                           password_hash=hash_password(password), role=Role.admin.value))
        db.commit()
        print(f"Admin '{username}' created.")
    finally:
        db.close()


if __name__ == "__main__":
    main()