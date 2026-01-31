#!/usr/bin/env python3
"""
Add is_admin column to users table
"""
import sys
sys.path.append('/app')

from app.database import engine
from sqlalchemy import text

def add_is_admin_column():
    """Add is_admin column if it doesn't exist"""
    print("Checking database schema...")
    
    with engine.connect() as conn:
        # Check if column exists
        result = conn.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='users' AND column_name='is_admin'
        """))
        
        if result.fetchone():
            print("✓ is_admin column already exists")
            return
        
        print("Adding is_admin column to users table...")
        conn.execute(text("""
            ALTER TABLE users 
            ADD COLUMN is_admin BOOLEAN DEFAULT FALSE
        """))
        conn.commit()
        print("✓ Column added successfully")

if __name__ == '__main__':
    try:
        add_is_admin_column()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
