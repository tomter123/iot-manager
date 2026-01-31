"""
Database migration to add private_ip and public_ip columns to devices table
"""
from sqlalchemy import create_engine, text
import os

DATABASE_URL = os.environ.get('DATABASE_URL', 'postgresql://postgres:postgres@db:5432/mqtt_ota')
engine = create_engine(DATABASE_URL)

def add_ip_columns():
    with engine.connect() as conn:
        # private_ip
        result = conn.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='devices' AND column_name='private_ip'
        """))
        if result.fetchone() is None:
            print("Adding private_ip column...")
            conn.execute(text("ALTER TABLE devices ADD COLUMN private_ip VARCHAR"))
            conn.commit()
            print("✓ private_ip column added")
        else:
            print("✓ private_ip column already exists")

        # public_ip
        result = conn.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='devices' AND column_name='public_ip'
        """))
        if result.fetchone() is None:
            print("Adding public_ip column...")
            conn.execute(text("ALTER TABLE devices ADD COLUMN public_ip VARCHAR"))
            conn.commit()
            print("✓ public_ip column added")
        else:
            print("✓ public_ip column already exists")

if __name__ == "__main__":
    print("Running device IP migration...")
    add_ip_columns()
    print("Migration complete!")
