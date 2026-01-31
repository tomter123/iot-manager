#!/usr/bin/env python3
"""
Initialize admin user in the database
Run this script to create the default admin account
"""
import sys
import os
sys.path.append('/app')

from app import crud, auth, models
from app.database import engine, SessionLocal

# Create all tables
models.Base.metadata.create_all(bind=engine)

# Admin credentials
ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin')

def init_admin():
    """Create admin user if it doesn't exist"""
    print("Checking for admin user...")
    
    existing_admin = crud.get_user_by_username(ADMIN_USERNAME)
    
    if existing_admin:
        print(f"✓ Admin user '{ADMIN_USERNAME}' already exists")
        return
    
    print(f"Creating admin user '{ADMIN_USERNAME}'...")
    hashed_password = auth.get_password_hash(ADMIN_PASSWORD)
    admin_user = crud.create_user(ADMIN_USERNAME, hashed_password, is_admin=True)
    
    print(f"✓ Admin user created successfully!")
    print(f"  Username: {ADMIN_USERNAME}")
    print(f"  Password: {ADMIN_PASSWORD}")
    print(f"\n⚠️  IMPORTANT: Change the admin password after first login!")

if __name__ == '__main__':
    try:
        init_admin()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
