"""
Database migration to add provisioning_status column to devices table
"""
from sqlalchemy import create_engine, text
import os

DATABASE_URL = os.environ.get('DATABASE_URL', 'postgresql://postgres:postgres@db:5432/mqtt_ota')
engine = create_engine(DATABASE_URL)

def add_provisioning_column():
    with engine.connect() as conn:
        # Check if column exists
        result = conn.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='devices' AND column_name='provisioning_status'
        """))
        
        if result.fetchone() is None:
            print("Adding provisioning_status column...")
            conn.execute(text("""
                ALTER TABLE devices 
                ADD COLUMN provisioning_status VARCHAR DEFAULT 'approved'
            """))
            conn.commit()
            print("✓ provisioning_status column added")
            
            # Update existing devices to be approved and ensure they have MQTT credentials
            print("Updating existing devices...")
            conn.execute(text("""
                UPDATE devices 
                SET provisioning_status = 'approved' 
                WHERE provisioning_status IS NULL OR provisioning_status = ''
            """))
            conn.commit()
            print("✓ Existing devices updated")
            
            # Make mqtt_username and mqtt_password nullable for new devices
            print("Updating column constraints...")
            conn.execute(text("""
                ALTER TABLE devices 
                ALTER COLUMN mqtt_username DROP NOT NULL,
                ALTER COLUMN mqtt_password DROP NOT NULL
            """))
            conn.commit()
            print("✓ Column constraints updated")
        else:
            print("✓ provisioning_status column already exists")

if __name__ == "__main__":
    print("Running provisioning migration...")
    add_provisioning_column()
    print("Migration complete!")
