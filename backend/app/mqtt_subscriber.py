import paho.mqtt.client as mqtt
import json
import logging
from sqlalchemy.orm import Session
from . import crud, models
from .database import SessionLocal
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MQTT_BROKER = os.getenv('MQTT_BROKER', 'mqtt')
MQTT_PORT = int(os.getenv('MQTT_PORT', 1883))

def get_db():
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()

def on_connect(client, userdata, flags, rc):
    logger.info(f"Connected to MQTT broker with result code {rc}")
    # Subscribe to all device topics
    client.subscribe("devices/+/telemetry")
    client.subscribe("devices/+/status")
    client.subscribe("devices/+/info")

def on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode('utf-8')
    
    logger.info(f"Received message on topic: {topic}")
    
    try:
        # Parse topic to get device MAC
        parts = topic.split('/')
        if len(parts) >= 3:
            device_mac = parts[1]
            message_type = parts[2]
            
            db = SessionLocal()
            try:
                device = crud.get_device_by_mac(db, device_mac)
                
                if not device:
                    logger.warning(f"Unknown device: {device_mac}")
                    return
                
                # Handle different message types
                if message_type == 'telemetry':
                    handle_telemetry(db, device, payload)
                elif message_type == 'status':
                    handle_status(db, device, payload)
                elif message_type == 'info':
                    handle_info(db, device, payload)
                    
            finally:
                db.close()
                
    except Exception as e:
        logger.error(f"Error processing message: {e}")

def handle_telemetry(db: Session, device: models.Device, payload: str):
    """Handle telemetry data from device"""
    try:
        data = json.loads(payload)
        voltage = data.get('voltage')
        current = data.get('current')
        power = data.get('power')
        
        if voltage is not None and current is not None and power is not None:
            crud.create_telemetry(db, device.id, voltage, current, power)
            logger.info(f"Telemetry saved for device {device.mac_address}: V={voltage}, I={current}, P={power}")
            
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON in telemetry: {payload}")
    except Exception as e:
        logger.error(f"Error handling telemetry: {e}")

def handle_status(db: Session, device: models.Device, payload: str):
    """Handle device status updates"""
    try:
        data = json.loads(payload)
        is_online = data.get('status') == 'online'
        ip_address = data.get('ip')
        private_ip = data.get('private_ip') or ip_address
        public_ip = data.get('public_ip')
        
        crud.update_device_status(db, device.id, is_online, ip_address, private_ip, public_ip)
        logger.info(f"Status update for device {device.mac_address}: online={is_online}")
        
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON in status: {payload}")
    except Exception as e:
        logger.error(f"Error handling status: {e}")

def handle_info(db: Session, device: models.Device, payload: str):
    """Handle device info updates (firmware version, etc.)"""
    try:
        data = json.loads(payload)
        firmware_version = data.get('firmware_version') or data.get('firmware')
        private_ip = data.get('private_ip')
        public_ip = data.get('public_ip')
        ip_address = data.get('ip')

        if private_ip or public_ip or ip_address:
            crud.update_device_status(
                db,
                device.id,
                device.is_online,
                ip_address,
                private_ip,
                public_ip
            )
        
        if firmware_version:
            crud.update_device_firmware_version(db, device.id, firmware_version)
            device.update_needed = False
            db.commit()
            
            logger.info(f"Info update for device {device.mac_address}: firmware={firmware_version}")
            
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON in info: {payload}")
    except Exception as e:
        logger.error(f"Error handling info: {e}")

def start_mqtt_subscriber():
    """Start the MQTT subscriber in a separate thread"""
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    
    # Set username/password for system subscriber
    # This should be a special admin user in mosquitto
    client.username_pw_set(
        os.getenv('MQTT_ADMIN_USER', 'admin'),
        os.getenv('MQTT_ADMIN_PASS', 'admin123')
    )
    
    logger.info(f"Connecting to MQTT broker at {MQTT_BROKER}:{MQTT_PORT}")
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_forever()

if __name__ == "__main__":
    start_mqtt_subscriber()
