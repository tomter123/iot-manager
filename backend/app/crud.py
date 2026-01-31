from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
from typing import Optional, List
import secrets
import string
import os
import subprocess
from .database import SessionLocal
from . import models

def get_user_by_username(username: str):
    db = SessionLocal()
    try:
        return db.query(models.User).filter(models.User.username == username).first()
    finally:
        db.close()

def get_user_by_username_db(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(username: str, hashed_password: str, is_admin: bool = False):
    db = SessionLocal()
    try:
        db_user = models.User(username=username, hashed_password=hashed_password, is_admin=is_admin)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    finally:
        db.close()

def get_all_users(db: Session):
    return db.query(models.User).all()

def delete_user(db: Session, user_id: int):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user and not user.is_admin:  # Don't allow deleting admin users
        db.delete(user)
        db.commit()
        return True
    return False

# Device CRUD operations
def generate_mqtt_credentials():
    """Generate unique MQTT username and password"""
    alphabet = string.ascii_letters + string.digits
    username = 'device_' + ''.join(secrets.choice(alphabet) for _ in range(12))
    password = ''.join(secrets.choice(alphabet) for _ in range(24))
    return username, password

def create_device(db: Session, mac_address: str, name: Optional[str] = None):
    mqtt_username, mqtt_password = generate_mqtt_credentials()
    device = models.Device(
        mac_address=mac_address,
        name=name or f"Device-{mac_address[-8:]}",
        mqtt_username=mqtt_username,
        mqtt_password=mqtt_password
    )
    db.add(device)
    db.commit()
    db.refresh(device)
    return device

def get_device_by_mac(db: Session, mac_address: str):
    return db.query(models.Device).filter(models.Device.mac_address == mac_address).first()

def get_device_by_mqtt_username(db: Session, mqtt_username: str):
    return db.query(models.Device).filter(models.Device.mqtt_username == mqtt_username).first()

def get_all_devices(db: Session):
    return db.query(models.Device).all()

def update_device_status(
    db: Session,
    device_id: int,
    is_online: bool,
    ip_address: Optional[str] = None,
    private_ip: Optional[str] = None,
    public_ip: Optional[str] = None
):
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if device:
        device.is_online = is_online
        device.last_seen = datetime.utcnow()
        if ip_address:
            device.ip_address = ip_address
        if private_ip:
            device.private_ip = private_ip
        if public_ip:
            device.public_ip = public_ip
        db.commit()
        db.refresh(device)
    return device

def update_device_firmware_version(db: Session, device_id: int, firmware_version: str):
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if device:
        device.firmware_version = firmware_version
        db.commit()
        db.refresh(device)
    return device

def delete_device(db: Session, device_id: int):
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if device:
        db.delete(device)
        db.commit()
        return True
    return False

# Firmware CRUD operations
def create_firmware(db: Session, version: str, filename: str, file_path: str, file_size: int, description: Optional[str] = None):
    # Mark all existing firmware as not latest
    db.query(models.Firmware).update({"is_latest": False})
    
    firmware = models.Firmware(
        version=version,
        filename=filename,
        file_path=file_path,
        file_size=file_size,
        description=description,
        is_latest=True
    )
    db.add(firmware)
    db.commit()
    db.refresh(firmware)
    return firmware

def get_firmware_by_version(db: Session, version: str):
    return db.query(models.Firmware).filter(models.Firmware.version == version).first()

def get_latest_firmware(db: Session):
    return db.query(models.Firmware).filter(models.Firmware.is_latest == True).first()

def get_all_firmware(db: Session):
    return db.query(models.Firmware).order_by(desc(models.Firmware.uploaded_at)).all()

def delete_firmware(db: Session, firmware_id: int):
    firmware = db.query(models.Firmware).filter(models.Firmware.id == firmware_id).first()
    if firmware:
        db.delete(firmware)
        db.commit()
        return True
    return False

# Telemetry CRUD operations
def create_telemetry(db: Session, device_id: int, voltage: float, current: float, power: float):
    telemetry = models.Telemetry(
        device_id=device_id,
        voltage=voltage,
        current=current,
        power=power
    )
    db.add(telemetry)
    db.commit()
    db.refresh(telemetry)
    return telemetry

def get_device_telemetry(db: Session, device_id: int, limit: int = 100):
    return db.query(models.Telemetry)\
        .filter(models.Telemetry.device_id == device_id)\
        .order_by(desc(models.Telemetry.timestamp))\
        .limit(limit)\
        .all()

# Device provisioning operations
def request_provisioning(db: Session, mac_address: str):
    """Device requests provisioning - creates device with pending status"""
    existing = get_device_by_mac(db, mac_address)
    if existing:
        if existing.provisioning_status == 'approved':
            return existing, 'already_approved'
        elif existing.provisioning_status == 'rejected':
            return existing, 'rejected'
        else:
            return existing, 'pending'
    
    device = models.Device(
        mac_address=mac_address,
        name=f"Device-{mac_address[-8:]}",
        provisioning_status='pending'
    )
    db.add(device)
    db.commit()
    db.refresh(device)
    return device, 'pending'

def approve_device(db: Session, device_id: int):
    """Admin approves device - generates MQTT credentials"""
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not device:
        return None
    
    if not device.mqtt_username:
        mqtt_username, mqtt_password = generate_mqtt_credentials()
        device.mqtt_username = mqtt_username
        device.mqtt_password = mqtt_password
    
    device.provisioning_status = 'approved'
    db.commit()
    db.refresh(device)
    _sync_device_mqtt_credentials(device)
    return device

def _sync_device_mqtt_credentials(device: models.Device) -> None:
    """Add/update device credentials in Mosquitto password file."""
    password_file = os.getenv('MOSQUITTO_PASSWORD_FILE', '/mosquitto/config/passwords.txt')
    if not device.mqtt_username or not device.mqtt_password:
        return
    try:
        cmd = [
            'mosquitto_passwd',
            '-b',
            password_file,
            device.mqtt_username,
            device.mqtt_password,
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        # Restart Mosquitto to reload password file
        _restart_mosquitto()
    except Exception as exc:
        print(f"Failed to sync MQTT credentials for {device.mac_address}: {exc}")

def _restart_mosquitto() -> None:
    """Restart Mosquitto container to reload credentials."""
    try:
        subprocess.run(
            ['docker', 'exec', 'projekt_mqtt_ota-mqtt-1', 'kill', '-HUP', '1'],
            check=True,
            capture_output=True,
            timeout=5
        )
        print("Mosquitto reloaded")
    except Exception as exc:
        print(f"Failed to reload Mosquitto: {exc}")

def reject_device(db: Session, device_id: int):
    """Admin rejects device"""
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not device:
        return None
    
    device.provisioning_status = 'rejected'
    db.commit()
    db.refresh(device)
    return device

def get_pending_devices(db: Session):
    """Get all devices waiting for approval"""
    return db.query(models.Device).filter(models.Device.provisioning_status == 'pending').all()

def get_latest_telemetry(db: Session, device_id: int):
    return db.query(models.Telemetry)\
        .filter(models.Telemetry.device_id == device_id)\
        .order_by(desc(models.Telemetry.timestamp))\
        .first()
