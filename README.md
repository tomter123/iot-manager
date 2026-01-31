# Energy Management System (EMS) - MQTT OTA Project

## Overview

A comprehensive Energy Management System for monitoring ESP32-based power meters with OTA (Over-The-Air) firmware updates, MQTT telemetry, and a web dashboard.

## Features

### 🔌 Device Management
- Register and manage ESP32 devices
- Unique MQTT credentials per device
- Real-time device status monitoring (online/offline)
- Device information tracking (MAC address, IP, firmware version)

### 📊 Telemetry Monitoring
- Real-time voltage, current, and power monitoring
- Historical data storage and visualization
- 5-second telemetry intervals
- Dashboard with live metrics

### 🔄 OTA Firmware Updates (HTTP, device-triggered)
- Upload and manage firmware (.bin)
- Firmware version history and “latest” marker
- Device-specific OTA trigger via MQTT
- ESP32 downloads firmware from server and updates itself

### 🔐 Security
- Per-device MQTT authentication
- Secure password generation
- User authentication for dashboard
- MQTT broker with password protection

### 🎯 Web Dashboard
- Device overview with status
- Real-time telemetry visualization
- Firmware upload and management
- Device registration with credentials

## Architecture

```
┌─────────────┐     MQTT      ┌──────────────┐
│   ESP32     │◄─────────────►│  Mosquitto   │
│ Power Meter │               │  MQTT Broker │
└─────────────┘               └──────┬───────┘
                                     │
                              ┌──────▼──────────┐
                              │ MQTT Subscriber │
                              │   (Backend)     │
                              └──────┬──────────┘
                                     │
┌─────────────┐               ┌─────▼──────┐      ┌──────────┐
│   Web       │◄─────────────►│  FastAPI   │◄────►│PostgreSQL│
│  Dashboard  │   REST API    │  Backend   │      │ Database │
└─────────────┘               └────────────┘      └──────────┘
```

## Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy, Paho-MQTT
- **Frontend**: React, Vite
- **Database**: PostgreSQL
- **MQTT Broker**: Eclipse Mosquitto
- **Device**: ESP32 (Arduino), ArduinoJson, PubSubClient
- **Deployment**: Docker, Docker Compose

## Getting Started

### Prerequisites

- Docker and Docker Compose
- ESP32 development board
- Power meter sensors (voltage & current)
- Arduino IDE with ESP32 support

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd projekt_mqtt_ota
```

2. **Start the services**
```bash
docker-compose up -d
```

This will start:
- PostgreSQL database (port 5432)
- Mosquitto MQTT broker (port 1883)
- FastAPI backend (port 8000, internal)
- MQTT subscriber service
- React frontend (port 3000, internal)
- Caddy reverse proxy (port 80, public entrypoint)

3. **Access the dashboard**
- Open http://localhost
- Register a new user account
- Login to access the dashboard

### Device Setup

1. **Register Device in Dashboard**
   - Click "Add Device" in the dashboard
   - Enter the MAC address of your ESP32
   - Save the generated MQTT credentials

2. **Configure ESP32**
  - Open `arduino/arduino_mqtt_provisioning/arduino_mqtt_provisioning.ino`
   - Update WiFi credentials:
     ```cpp
     const char* ssid = "YOUR_SSID";
     const char* wifi_password = "YOUR_WIFI_PASSWORD";
     ```
   - Update MQTT settings:
     ```cpp
     const char* mqtt_server = "YOUR_SERVER_IP";
     const char* mqtt_user = "DEVICE_MQTT_USERNAME";
     const char* mqtt_pass = "DEVICE_MQTT_PASSWORD";
     ```
   - Update backend URL:
     ```cpp
     const char* backend_url = "http://YOUR_SERVER_IP";
     ```

3. **Add MQTT Credentials to Broker**
   ```bash
   # Get MQTT container name
   docker ps | grep mosquitto
   
   # Add device credentials
   docker exec -it <container_name> mosquitto_passwd -b /mosquitto/config/passwords.txt <mqtt_username> <mqtt_password>
   
   # Reload Mosquitto
   docker exec -it <container_name> kill -HUP 1
   ```

4. **Upload to ESP32**
   - Install required libraries in Arduino IDE:
     - WiFi (built-in)
     - PubSubClient
     - ArduinoJson
     - HTTPClient (built-in)
   - Select ESP32 board
   - Upload the sketch

## API Documentation

### Device Endpoints

- `POST /api/devices` - Register new device
- `GET /api/devices` - List all devices
- `GET /api/devices/{id}` - Get device details
- `DELETE /api/devices/{id}` - Delete device
- `GET /api/devices/{id}/telemetry` - Get device telemetry

### Firmware Endpoints

- `POST /api/firmware/upload` - Upload firmware (.bin)
- `GET /api/firmware` - List all firmware
- `GET /api/firmware/{id}/download` - Download firmware
- `DELETE /api/firmware/{id}` - Delete firmware
- `PATCH /api/firmware/{id}/set-latest` - Mark as latest

### OTA Endpoints (device-specific)

- `POST /api/devices/{id}/ota/start` - Trigger OTA (optional `firmware_id`)
- `POST /api/devices/{id}/ota/stop` - Cancel OTA

## MQTT Topics

Device topics use MAC address as identifier:

- `devices/{MAC}/telemetry` - Device sends telemetry data
  ```json
  {
    "voltage": 230.5,
    "current": 2.3,
    "power": 529.15,
    "timestamp": 123456
  }
  ```

- `devices/{MAC}/status` - Device status updates
  ```json
  {
    "status": "online",
    "private_ip": "192.168.1.100",
    "public_ip": "203.0.113.10",
    "rssi": -45,
    "ota": "idle"
  }
  ```

- `devices/{MAC}/info` - Device information
  ```json
  {
    "firmware": "1.0.0",
    "mac": "AABBCCDDEEFF",
    "private_ip": "192.168.1.100"
  }
  ```

- `devices/{MAC}/ota` - OTA command (JSON)
  ```json
  {
    "command": "start",
    "firmware_url": "http://YOUR_SERVER_IP/api/firmware/123/download"
  }
  ```

- `devices/{MAC}/ota` - OTA command topic
  - Payload: `"update"` - Triggers OTA update

## Database Schema

### Users
- `id` - Primary key
- `username` - Unique username
- `hashed_password` - Password hash

### Devices
- `id` - Primary key
- `mac_address` - Unique MAC address
- `name` - Device name
- `ip_address` - Current IP
- `mqtt_username` - Unique MQTT username
- `mqtt_password` - MQTT password
- `firmware_version` - Current firmware
- `is_online` - Online status
- `last_seen` - Last activity timestamp
- `update_needed` - Update flag
- `created_at` - Registration timestamp

### Firmware
- `id` - Primary key
- `version` - Firmware version (unique)
- `filename` - Original filename
- `file_path` - Storage path
- `file_size` - File size in bytes
- `description` - Version description
- `uploaded_at` - Upload timestamp
- `is_latest` - Latest version flag

### Telemetry
- `id` - Primary key
- `device_id` - Foreign key to devices
- `timestamp` - Reading timestamp
- `voltage` - Voltage reading (V)
- `current` - Current reading (A)
- `power` - Power reading (W)

## Configuration

### Environment Variables

**Backend:**
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT secret key
- `MQTT_BROKER` - MQTT broker hostname
- `MQTT_PORT` - MQTT broker port
- `MQTT_ADMIN_USER` - Admin MQTT username
- `MQTT_ADMIN_PASS` - Admin MQTT password

**Frontend:**
- `VITE_API_BASE` - Backend API URL

### Security Notes

⚠️ **Production Deployment:**
1. Change `SECRET_KEY` in docker-compose.yml
2. Change MQTT admin credentials
3. Use strong PostgreSQL passwords
4. Enable HTTPS/TLS for web and MQTT (optional)
5. Use proper firewall rules
6. Regular security updates

## Troubleshooting

### Device Not Connecting to MQTT
1. Check MQTT credentials are added to Mosquitto
2. Verify device can reach MQTT broker IP
3. Check MQTT broker logs: `docker logs <mqtt_container>`
4. Ensure firewall allows port 1883

### No Telemetry Data
1. Verify device is registered in database
2. Check MQTT subscriber is running: `docker ps`
3. View subscriber logs: `docker logs <mqtt_subscriber_container>`
4. Test MQTT connection with mosquitto_sub

### OTA Update Fails
1. Ensure firmware file is uploaded correctly
2. Check ESP32 has enough free flash space
3. Verify backend URL is accessible from device
4. Check ESP32 serial output for error messages

### Dashboard Not Loading
1. Check all containers are running: `docker ps`
2. Verify backend is accessible: `curl http://localhost/api/health`
3. Check frontend container logs: `docker logs <frontend_container>`

## Development

### Running Locally

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**MQTT Subscriber:**
```bash
cd backend
python -m app.mqtt_subscriber
```

### Adding New Features

1. **Database Changes**: Update models in `backend/app/models.py`
2. **CRUD Operations**: Add functions in `backend/app/crud.py`
3. **API Endpoints**: Update `backend/app/main.py`
4. **Frontend**: Update `frontend/src/App.jsx`

## License

MIT License

## Support

For issues and questions, please create an issue in the repository.

## Contributors

- Your Name

## Acknowledgments

- Eclipse Mosquitto
- FastAPI
- React
- ESP32 Community
