# Project Structure

```
projekt_mqtt_ota/
├── README.md                          # Main documentation
├── QUICKSTART.md                      # Quick setup guide
├── docker-compose.yml                 # Docker orchestration
├── Caddyfile                           # Reverse proxy (port 80)
├── mqtt_credentials.sh                # MQTT credential helper (Linux/Mac)
├── mqtt_credentials.bat               # MQTT credential helper (Windows)
│
├── android/                           # Android mobile app
│   ├── README.md
│   └── app/
│       └── src/
│           └── main/
│               └── kotlin/
│                   └── com/
│                       └── example/
│                           └── MainActivity.kt
│
├── arduino/                           # ESP32 firmware
│   ├── README.md                      # Arduino setup guide
│   └── arduino_mqtt_provisioning/     # Main ESP32 sketch folder
│
├── backend/                           # Python FastAPI backend
│   ├── Dockerfile                     # Backend container config
│   ├── requirements.txt               # Python dependencies
│   ├── sync_mqtt_credentials.py      # MQTT credential sync script
│   └── app/
│       ├── __init__.py
│       ├── main.py                   # FastAPI app and API endpoints
│       ├── models.py                 # SQLAlchemy database models
│       ├── database.py               # Database configuration
│       ├── crud.py                   # Database CRUD operations
│       ├── auth.py                   # Authentication logic
│       └── mqtt_subscriber.py        # MQTT telemetry subscriber
│
├── frontend/                          # React web dashboard
│   ├── Dockerfile                     # Frontend container config
│   ├── package.json                   # Node.js dependencies
│   ├── index.html                     # HTML entry point
│   └── src/
│       ├── main.jsx                  # React entry point
│       ├── App.jsx                   # Main React component
│       └── App.css                   # Dashboard styles
│
├── mosquitto/                         # MQTT broker configuration
│   ├── README.md                      # MQTT setup instructions
│   ├── mosquitto.conf                # Mosquitto configuration
│   └── passwords.txt                 # MQTT user passwords
│
└── docs/                             # Additional documentation
    └── README_si.md                  # Slovenian documentation
```

## Component Descriptions

### Root Level

- **docker-compose.yml**: Orchestrates all services (database, MQTT, backend, frontend)
- **README.md**: Complete project documentation
- **QUICKSTART.md**: Step-by-step setup guide
- **mqtt_credentials.sh/.bat**: Helper scripts for managing MQTT credentials

### Backend (`/backend`)

**Purpose**: REST API server and MQTT subscriber

**Key Files**:
- `main.py`: FastAPI application with all REST endpoints
- `models.py`: Database schema definitions (User, Device, Firmware, Telemetry)
- `crud.py`: Database operations (create, read, update, delete)
- `mqtt_subscriber.py`: Subscribes to MQTT topics and processes telemetry
- `auth.py`: User authentication and JWT token handling
- `database.py`: PostgreSQL connection configuration
- `sync_mqtt_credentials.py`: Syncs device credentials to Mosquitto

**APIs Provided**:
- `/api/auth/*` - User authentication
- `/api/devices/*` - Device management
- `/api/firmware/*` - Firmware upload/download
- `/api/devices/{id}/ota/*` - Device OTA trigger

### Frontend (`/frontend`)

**Purpose**: Web dashboard for monitoring and management

**Key Files**:
- `App.jsx`: Main React component with all views
- `App.css`: Complete styling for dashboard
- `main.jsx`: React application entry point

**Views**:
- Login/Registration
- Device List & Monitoring
- Device Details & Telemetry
- Firmware Management

### Arduino (`/arduino`)

**Purpose**: ESP32 firmware for power meter monitoring

**Key Files**:
- `arduino_mqtt_provisioning.ino`: Complete ESP32 sketch

**Features**:
- WiFi connectivity
- MQTT telemetry publishing
- OTA firmware updates
- Power meter reading (voltage, current, power)
- Status reporting

### Mosquitto (`/mosquitto`)

**Purpose**: MQTT broker configuration

**Key Files**:
- `mosquitto.conf`: Broker settings
- `passwords.txt`: User credentials (hashed)

**Configuration**:
- Authentication required
- Per-device credentials
- Admin user for backend subscriber

### Android (`/android`)

**Purpose**: Mobile app (template/placeholder)

**Status**: Basic structure provided for future development

## Data Flow

### Telemetry Flow
```
ESP32 → MQTT Broker → MQTT Subscriber → PostgreSQL → REST API → Dashboard
```

1. ESP32 reads sensors
2. Publishes JSON to MQTT topic `devices/{MAC}/telemetry`
3. MQTT Subscriber receives and parses data
4. Saves to PostgreSQL database
5. Dashboard fetches via REST API
6. Displays in real-time

### OTA Update Flow (device-triggered)
```
Dashboard → Upload Firmware → Trigger OTA → MQTT Command → ESP32 Download → Install
```

1. User uploads .bin file via dashboard
2. Backend stores in `/app/firmware_storage`
3. User triggers OTA for a specific device
4. Backend sends MQTT message with firmware URL
5. ESP32 downloads firmware via HTTP
6. Installs and reboots

### Device Registration Flow
```
Dashboard → REST API → Database → Generate MQTT Credentials → User Configures ESP32
```

1. User enters MAC address in dashboard
2. Backend generates unique MQTT username/password
3. Saves device to database
4. Returns credentials to user
5. User adds credentials to Mosquitto
6. User configures ESP32 with credentials

## Database Schema

### users
- User accounts for dashboard access

### devices
- Registered ESP32 devices
- Includes MAC, IP, MQTT credentials, firmware version, online status

### firmware
- Firmware version history
- Binary file storage paths

### telemetry
- Time-series sensor data
- Voltage, current, power readings

## Environment Variables

### Backend
- `DATABASE_URL`: PostgreSQL connection
- `SECRET_KEY`: JWT signing key
- `MQTT_BROKER`: MQTT broker hostname
- `MQTT_PORT`: MQTT broker port
- `MQTT_ADMIN_USER`: Admin MQTT username
- `MQTT_ADMIN_PASS`: Admin MQTT password

### Frontend
- `VITE_API_BASE`: Backend API URL

## Ports

- `80`: Web dashboard + API (Caddy reverse proxy)
- `3000`: Frontend (internal)
- `8000`: Backend REST API (internal)
- `5432`: PostgreSQL database
- `1883`: MQTT broker
- `9001`: MQTT WebSocket (if enabled)

## Docker Volumes

- `db-data`: PostgreSQL data persistence
- `mqtt-data`: MQTT broker persistence
- `mqtt-logs`: MQTT broker logs
- `firmware-storage`: OTA firmware files

## Networks

- `ems-network`: Bridge network connecting all containers

## Development vs Production

### Development
- Current setup with default credentials
- Hot-reload enabled
- Detailed logging
- No HTTPS/TLS

### Production Changes Needed
1. Change all default passwords
2. Enable HTTPS for web interface
3. Enable TLS for MQTT (port 8883)
4. Use environment files for secrets
5. Enable database backups
6. Set up monitoring/alerting
7. Use reverse proxy (nginx)
8. Implement rate limiting

## Adding New Features

### New API Endpoint
1. Add route in `backend/app/main.py`
2. Add CRUD function in `backend/app/crud.py`
3. Update model if needed in `backend/app/models.py`

### New Frontend View
1. Add component in `frontend/src/App.jsx`
2. Add styling in `frontend/src/App.css`
3. Add navigation button

### New MQTT Topic
1. Subscribe in `backend/app/mqtt_subscriber.py`
2. Add handler function
3. Update ESP32 to publish

### New Database Table
1. Add model in `backend/app/models.py`
2. Restart backend (auto-creates table)
3. Add CRUD operations
4. Add API endpoints

## Security Considerations

### Current Implementation
- ✅ Password hashing (bcrypt)
- ✅ JWT tokens for API auth
- ✅ Per-device MQTT credentials
- ✅ MQTT authentication required

### Missing (for production)
- ❌ HTTPS/TLS
- ❌ MQTT TLS
- ❌ Rate limiting
- ❌ Input validation
- ❌ SQL injection protection (use parameterized queries)
- ❌ CORS restrictions
- ❌ API key management
- ❌ Audit logging

## Monitoring and Logs

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f mqtt-subscriber
docker-compose logs -f mqtt
```

### Check Container Status
```bash
docker-compose ps
docker stats
```

### Database Access
```bash
docker exec -it <postgres_container> psql -U postgres -d mqtt_ota
```

### MQTT Testing
```bash
# Subscribe to all topics
mosquitto_sub -h localhost -t 'devices/#' -u admin -P admin123

# Publish test message
mosquitto_pub -h localhost -t 'devices/TEST/telemetry' -u admin -P admin123 -m '{"voltage":230,"current":2,"power":460}'
```

## Backup and Recovery

### Database Backup
```bash
docker exec <postgres_container> pg_dump -U postgres mqtt_ota > backup.sql
```

### Database Restore
```bash
cat backup.sql | docker exec -i <postgres_container> psql -U postgres mqtt_ota
```

### Firmware Backup
```bash
docker cp <backend_container>:/app/firmware_storage ./firmware_backup
```

---

For setup instructions, see [QUICKSTART.md](QUICKSTART.md)
For detailed documentation, see [README.md](README.md)
