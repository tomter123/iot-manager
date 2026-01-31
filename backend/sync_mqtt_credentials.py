#!/usr/bin/env python3
"""
Script to sync device MQTT credentials from database to Mosquitto
Run this after creating new devices
"""
import subprocess
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

# Import models
sys.path.append('/app')
from app import models

DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@db:5432/mqtt_ota')
MOSQUITTO_PASSWORD_FILE = '/mosquitto/config/passwords.txt'

def sync_credentials():
    """Sync all device credentials to Mosquitto"""
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # First, ensure admin user exists
        print("Adding admin user to Mosquitto...")
        admin_user = os.getenv('MQTT_ADMIN_USER', 'admin')
        admin_pass = os.getenv('MQTT_ADMIN_PASS', 'admin123')
        try:
            cmd = [
                'mosquitto_passwd',
                '-b',
                MOSQUITTO_PASSWORD_FILE,
                admin_user,
                admin_pass
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            print(f"✓ Admin user configured")
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to add admin user: {e}")
        
        devices = db.query(models.Device).all()
        
        print(f"\nSyncing {len(devices)} devices to Mosquitto...")
        
        for device in devices:
            try:
                # Use mosquitto_passwd to add/update credentials
                cmd = [
                    'mosquitto_passwd',
                    '-b',
                    MOSQUITTO_PASSWORD_FILE,
                    device.mqtt_username,
                    device.mqtt_password
                ]
                subprocess.run(cmd, check=True, capture_output=True)
                print(f"✓ Synced device: {device.mac_address} ({device.mqtt_username})")
                
            except subprocess.CalledProcessError as e:
                print(f"✗ Failed to sync device {device.mac_address}: {e}")
        
        # Reload Mosquitto to apply changes
        print("\nReloading Mosquitto configuration...")
        subprocess.run(['docker', 'exec', 'projekt_mqtt_ota-mqtt-1', 'kill', '-HUP', '1'], check=True)
        print("✓ Mosquitto reloaded")
        
    finally:
        db.close()

if __name__ == '__main__':
    sync_credentials()
