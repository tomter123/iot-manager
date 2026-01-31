from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import os
import paho.mqtt.publish as publish
import shutil
import json
from . import auth, crud, models
from .database import engine, SessionLocal

# MQTT Broker host for external devices (ESP32)
# Set this to your host machine's IP address that ESP32 can reach
MQTT_BROKER_HOST = os.getenv('MQTT_BROKER_HOST', '192.168.1.198')
MQTT_BROKER = os.getenv('MQTT_BROKER', 'mqtt')
MQTT_PORT = int(os.getenv('MQTT_PORT', 1883))
MQTT_ADMIN_USER = os.getenv('MQTT_ADMIN_USER', 'admin')
MQTT_ADMIN_PASS = os.getenv('MQTT_ADMIN_PASS', 'admin123')
FIRMWARE_STORAGE_DIR = os.getenv('FIRMWARE_STORAGE_DIR', '/app/firmware_storage')
PUBLIC_BASE_URL = os.getenv('PUBLIC_BASE_URL', f'http://{os.getenv("MQTT_BROKER_HOST", "192.168.1.198")}')

# Ensure firmware storage directory exists
os.makedirs(FIRMWARE_STORAGE_DIR, exist_ok=True)

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="MQTT OTA Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic schemas
class DeviceCreate(BaseModel):
    mac_address: str
    name: Optional[str] = None

class DeviceResponse(BaseModel):
    id: int
    mac_address: str
    name: Optional[str]
    ip_address: Optional[str]
    private_ip: Optional[str]
    public_ip: Optional[str]
    firmware_version: Optional[str]
    is_online: Optional[bool] = False
    last_seen: Optional[datetime]
    update_needed: Optional[bool] = False
    mqtt_username: Optional[str]
    provisioning_status: str
    created_at: Optional[datetime]

    class Config:
        orm_mode = True
        from_attributes = True

class TelemetryResponse(BaseModel):
    id: int
    device_id: int
    timestamp: datetime
    voltage: Optional[float]
    current: Optional[float]
    power: Optional[float]

    class Config:
        orm_mode = True
        from_attributes = True

class FirmwareResponse(BaseModel):
    id: int
    version: str
    filename: str
    file_size: int
    description: Optional[str]
    uploaded_at: datetime
    is_latest: bool

    class Config:
        orm_mode = True
        from_attributes = True

# Auth endpoints
@app.post('/api/auth/register')
def register(user: auth.UserCreate):
    if crud.get_user_by_username(user.username):
        raise HTTPException(status_code=400, detail='User exists')
    hashed = auth.get_password_hash(user.password)
    u = crud.create_user(user.username, hashed)
    return {"id": u.id, "username": u.username}

@app.post('/api/auth/login')
def login(form_data: auth.UserLogin, db: Session = Depends(get_db)):
    user = crud.get_user_by_username_db(db, form_data.username)
    if not user:
        raise HTTPException(status_code=401, detail='Invalid credentials')
    if not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail='Invalid credentials')
    token = auth.create_token({"sub": user.username})
    return {"access_token": token, "is_admin": user.is_admin, "username": user.username}

class PasswordChange(BaseModel):
    current_password: str
    new_password: str

@app.post('/api/auth/change-password')
def change_password(data: PasswordChange, current_user: str = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = crud.get_user_by_username_db(db, current_user)
    if not user:
        raise HTTPException(status_code=404, detail='User not found')
    if not auth.verify_password(data.current_password, user.hashed_password):
        raise HTTPException(status_code=401, detail='Current password is incorrect')
    user.hashed_password = auth.get_password_hash(data.new_password)
    db.commit()
    return {"message": "Password changed successfully"}

# User management endpoints
@app.get('/api/users')
def get_users(db: Session = Depends(get_db)):
    users = crud.get_all_users(db)
    return [{"id": u.id, "username": u.username, "is_admin": u.is_admin} for u in users]

@app.delete('/api/users/{user_id}')
def delete_user(user_id: int, db: Session = Depends(get_db)):
    if not crud.delete_user(db, user_id):
        raise HTTPException(status_code=404, detail='User not found')
    return {"message": "User deleted"}

# Device provisioning endpoints
@app.post('/api/provisioning/request')
def request_device_provisioning(mac_address: str, db: Session = Depends(get_db)):
    """Device requests provisioning by sending its MAC address"""
    device, status = crud.request_provisioning(db, mac_address)
    
    if status == 'already_approved':
        # Return MQTT credentials for already approved devices
        return {
            "status": "approved",
            "device_id": device.id,
            "mqtt_username": device.mqtt_username,
            "mqtt_password": device.mqtt_password,
            "mqtt_broker": MQTT_BROKER_HOST,
            "mqtt_port": 1883
        }
    elif status == 'rejected':
        raise HTTPException(status_code=403, detail='Device has been rejected')
    else:
        # Device is pending approval
        return {
            "status": "pending",
            "device_id": device.id,
            "message": "Waiting for admin approval"
        }

@app.get('/api/provisioning/status/{mac_address}')
def check_provisioning_status(mac_address: str, db: Session = Depends(get_db)):
    """Device checks if it has been approved"""
    device = crud.get_device_by_mac(db, mac_address)
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')
    
    if device.provisioning_status == 'approved':
        return {
            "status": "approved",
            "mqtt_username": device.mqtt_username,
            "mqtt_password": device.mqtt_password,
            "mqtt_broker": MQTT_BROKER_HOST,
            "mqtt_port": 1883
        }
    elif device.provisioning_status == 'rejected':
        return {"status": "rejected", "message": "Device has been rejected"}
    else:
        return {"status": "pending", "message": "Waiting for admin approval"}

@app.get('/api/provisioning/pending')
def get_pending_devices_list(db: Session = Depends(get_db)):
    """Get all devices waiting for approval"""
    devices = crud.get_pending_devices(db)
    return [{"id": d.id, "mac_address": d.mac_address, "name": d.name, "created_at": d.created_at} for d in devices]

@app.post('/api/provisioning/approve/{device_id}')
def approve_device_provisioning(device_id: int, db: Session = Depends(get_db)):
    """Admin approves device provisioning"""
    device = crud.approve_device(db, device_id)
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')
    return {
        "message": "Device approved",
        "device_id": device.id,
        "mqtt_username": device.mqtt_username
    }

@app.post('/api/provisioning/reject/{device_id}')
def reject_device_provisioning(device_id: int, db: Session = Depends(get_db)):
    """Admin rejects device provisioning"""
    device = crud.reject_device(db, device_id)
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')
    return {"message": "Device rejected"}

# Device endpoints
@app.post('/api/devices', response_model=DeviceResponse)
def create_device(device: DeviceCreate, db: Session = Depends(get_db)):
    existing = crud.get_device_by_mac(db, device.mac_address)
    if existing:
        raise HTTPException(status_code=400, detail='Device with this MAC address already exists')
    return crud.create_device(db, device.mac_address, device.name)

@app.get('/api/devices', response_model=List[DeviceResponse])
def get_devices(db: Session = Depends(get_db)):
    return crud.get_all_devices(db)

@app.get('/api/devices/{device_id}', response_model=DeviceResponse)
def get_device(device_id: int, db: Session = Depends(get_db)):
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')
    return device

@app.delete('/api/devices/{device_id}')
def delete_device(device_id: int, db: Session = Depends(get_db)):
    if not crud.delete_device(db, device_id):
        raise HTTPException(status_code=404, detail='Device not found')
    return {"message": "Device deleted"}

@app.get('/api/devices/{device_id}/telemetry', response_model=List[TelemetryResponse])
def get_device_telemetry(device_id: int, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_device_telemetry(db, device_id, limit)

# OTA endpoints (device-specific, MQTT-triggered)
def _publish_ota_command(device_mac: str, command: str, firmware_url: str = None) -> None:
    topic = f"devices/{device_mac}/ota"
    if firmware_url:
        payload = json.dumps({"command": command, "firmware_url": firmware_url})
    else:
        payload = command
    
    publish.single(
        topic,
        payload=payload,
        hostname=MQTT_BROKER,
        port=MQTT_PORT,
        auth={"username": MQTT_ADMIN_USER, "password": MQTT_ADMIN_PASS},
    )

@app.post('/api/devices/{device_id}/ota/start')
def start_device_ota(device_id: int, firmware_id: Optional[int] = None, db: Session = Depends(get_db)):
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')
    if device.provisioning_status != 'approved' or not device.mqtt_username:
        raise HTTPException(status_code=400, detail='Device not provisioned')

    # Get firmware (either specified or latest)
    if firmware_id:
        firmware = db.query(models.Firmware).filter(models.Firmware.id == firmware_id).first()
    else:
        firmware = db.query(models.Firmware).filter(models.Firmware.is_latest == True).first()
    
    if not firmware:
        raise HTTPException(status_code=404, detail='No firmware available')

    # Construct firmware URL accessible by device
    base_url = PUBLIC_BASE_URL or f"http://{MQTT_BROKER_HOST}:8000"
    firmware_url = f"{base_url}/api/firmware/{firmware.id}/download"
    
    _publish_ota_command(device.mac_address, 'start', firmware_url)
    device.update_needed = True
    db.commit()
    return {
        "message": "OTA triggered", 
        "device_id": device.id,
        "firmware_version": firmware.version,
        "firmware_url": firmware_url
    }

@app.post('/api/devices/{device_id}/ota/stop')
def stop_device_ota(device_id: int, db: Session = Depends(get_db)):
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail='Device not found')
    if device.provisioning_status != 'approved' or not device.mqtt_username:
        raise HTTPException(status_code=400, detail='Device not provisioned')

    _publish_ota_command(device.mac_address, 'stop')
    return {"message": "OTA cancelled", "device_id": device.id}

# Firmware management endpoints
@app.post('/api/firmware/upload', response_model=FirmwareResponse)
async def upload_firmware(
    version: str,
    file: UploadFile = File(...),
    description: Optional[str] = None,
    is_latest: bool = False,
    db: Session = Depends(get_db)
):
    if not file.filename.endswith('.bin'):
        raise HTTPException(status_code=400, detail='Only .bin files are allowed')
    
    # Check if version already exists
    existing = db.query(models.Firmware).filter(models.Firmware.version == version).first()
    if existing:
        raise HTTPException(status_code=400, detail='Version already exists')
    
    # Save file
    file_path = os.path.join(FIRMWARE_STORAGE_DIR, file.filename)
    with open(file_path, 'wb') as f:
        shutil.copyfileobj(file.file, f)
    
    file_size = os.path.getsize(file_path)
    
    # If this is latest, unmark all others
    if is_latest:
        db.query(models.Firmware).update({models.Firmware.is_latest: False})
    
    # Create firmware record
    firmware = models.Firmware(
        version=version,
        filename=file.filename,
        file_path=file_path,
        file_size=file_size,
        description=description,
        is_latest=is_latest
    )
    db.add(firmware)
    db.commit()
    db.refresh(firmware)
    return firmware

@app.get('/api/firmware', response_model=List[FirmwareResponse])
def list_firmware(db: Session = Depends(get_db)):
    return db.query(models.Firmware).order_by(models.Firmware.uploaded_at.desc()).all()

@app.get('/api/firmware/{firmware_id}/download')
def download_firmware(firmware_id: int, db: Session = Depends(get_db)):
    firmware = db.query(models.Firmware).filter(models.Firmware.id == firmware_id).first()
    if not firmware:
        raise HTTPException(status_code=404, detail='Firmware not found')
    
    if not os.path.exists(firmware.file_path):
        raise HTTPException(status_code=404, detail='File not found on server')
    
    return FileResponse(
        firmware.file_path,
        media_type='application/octet-stream',
        filename=firmware.filename
    )

@app.delete('/api/firmware/{firmware_id}')
def delete_firmware(firmware_id: int, db: Session = Depends(get_db)):
    firmware = db.query(models.Firmware).filter(models.Firmware.id == firmware_id).first()
    if not firmware:
        raise HTTPException(status_code=404, detail='Firmware not found')
    
    # Delete file
    if os.path.exists(firmware.file_path):
        os.remove(firmware.file_path)
    
    # Delete record
    db.delete(firmware)
    db.commit()
    return {"message": "Firmware deleted"}

@app.patch('/api/firmware/{firmware_id}/set-latest')
def set_latest_firmware(firmware_id: int, db: Session = Depends(get_db)):
    firmware = db.query(models.Firmware).filter(models.Firmware.id == firmware_id).first()
    if not firmware:
        raise HTTPException(status_code=404, detail='Firmware not found')
    
    # Unmark all others
    db.query(models.Firmware).update({models.Firmware.is_latest: False})
    firmware.is_latest = True
    db.commit()
    db.refresh(firmware)
    return firmware

@app.get('/api/health')
def health():
    return {"status": "ok"}
