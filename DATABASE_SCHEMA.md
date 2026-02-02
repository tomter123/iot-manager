# Database Schema - EMS MQTT OTA System

## Entity Relationship Diagram (ERD)

```
┌─────────────────────────┐
│       users             │
├─────────────────────────┤
│ id (PK)                 │
│ username (UNIQUE)       │
│ hashed_password         │
│ is_admin                │
└─────────────────────────┘


┌────────────────────────────────────┐
│           devices                  │
├────────────────────────────────────┤
│ id (PK)                            │
│ mac_address (UNIQUE)               │
│ name                               │
│ ip_address                         │
│ private_ip                         │
│ public_ip                          │
│ mqtt_username (UNIQUE)             │
│ mqtt_password                      │
│ firmware_version                   │
│ is_online                          │
│ last_seen                          │
│ update_needed                      │
│ provisioning_status                │
│ created_at                         │
└────────────────────────────────────┘
            │
            │ 1:N
            │ (back_populates)
            ▼
┌────────────────────────────────────┐
│         telemetry                  │
├────────────────────────────────────┤
│ id (PK)                            │
│ device_id (FK) ──────┐             │
│ timestamp (indexed)  │             │
│ voltage              │             │
│ current              │             │
│ power                │             │
└────────────────────────────────────┘
                       │
            Foreign Key│
                       ▼
                   devices.id


┌────────────────────────────────────┐
│       firmware                     │
├────────────────────────────────────┤
│ id (PK)                            │
│ version (UNIQUE, indexed)          │
│ filename                           │
│ file_path                          │
│ file_size                          │
│ description                        │
│ uploaded_at                        │
│ is_latest                          │
└────────────────────────────────────┘
```

## Table Descriptions

### 1. users
**Purpose**: Store user accounts for dashboard access

| Column          | Type      | Constraints           | Description                    |
|-----------------|-----------|----------------------|--------------------------------|
| id              | INTEGER   | PRIMARY KEY          | Auto-incrementing ID           |
| username        | STRING    | UNIQUE, NOT NULL     | Login username                 |
| hashed_password | STRING    | NOT NULL             | Bcrypt hashed password         |
| is_admin        | BOOLEAN   | DEFAULT FALSE        | Admin flag for privileges      |

**Indexes**: 
- PRIMARY KEY on `id`
- UNIQUE INDEX on `username`

---

### 2. devices
**Purpose**: Store registered ESP32 devices and their configuration

| Column               | Type      | Constraints              | Description                           |
|----------------------|-----------|-------------------------|---------------------------------------|
| id                   | INTEGER   | PRIMARY KEY             | Auto-incrementing ID                  |
| mac_address          | STRING    | UNIQUE, NOT NULL        | Device MAC address                    |
| name                 | STRING    | NULLABLE                | User-friendly device name             |
| ip_address           | STRING    | NULLABLE                | Current IP address                    |
| private_ip           | STRING    | NULLABLE                | Private network IP address            |
| public_ip            | STRING    | NULLABLE                | Public IP address                     |
| mqtt_username        | STRING    | UNIQUE, NULLABLE        | Unique MQTT username                  |
| mqtt_password        | STRING    | NULLABLE                | MQTT password (plain text)            |
| firmware_version     | STRING    | NULLABLE                | Current firmware version              |
| is_online            | BOOLEAN   | DEFAULT FALSE           | Online/offline status                 |
| last_seen            | DATETIME  | NULLABLE                | Last communication timestamp          |
| update_needed        | BOOLEAN   | DEFAULT FALSE           | Firmware update available flag        |
| provisioning_status  | STRING    | DEFAULT 'pending'       | Status: pending, approved, rejected   |
| created_at           | DATETIME  | DEFAULT CURRENT_TIME    | Device registration timestamp         |

**Indexes**: 
- PRIMARY KEY on `id`
- UNIQUE INDEX on `mac_address`
- UNIQUE INDEX on `mqtt_username`

**Relationships**:
- ONE-TO-MANY with `telemetry` (one device has many telemetry records)

---

### 3. telemetry
**Purpose**: Store time-series sensor data from devices

| Column    | Type      | Constraints              | Description                    |
|-----------|-----------|-------------------------|--------------------------------|
| id        | INTEGER   | PRIMARY KEY             | Auto-incrementing ID           |
| device_id | INTEGER   | FOREIGN KEY, NOT NULL   | Reference to devices.id        |
| timestamp | DATETIME  | DEFAULT CURRENT_TIME    | Reading timestamp              |
| voltage   | FLOAT     | NULLABLE                | Voltage reading (V)            |
| current   | FLOAT     | NULLABLE                | Current reading (A)            |
| power     | FLOAT     | NULLABLE                | Power reading (W)              |

**Indexes**: 
- PRIMARY KEY on `id`
- INDEX on `timestamp`
- FOREIGN KEY on `device_id` → `devices.id`

**Relationships**:
- MANY-TO-ONE with `devices` (many telemetry records belong to one device)

**Cascade**: 
- ON DELETE CASCADE (deleting device removes all telemetry)

---

### 4. firmware
**Purpose**: Store firmware versions and metadata

| Column      | Type      | Constraints              | Description                        |
|-------------|-----------|-------------------------|------------------------------------|
| id          | INTEGER   | PRIMARY KEY             | Auto-incrementing ID               |
| version     | STRING    | UNIQUE, NOT NULL        | Firmware version string            |
| filename    | STRING    | NOT NULL                | Original filename                  |
| file_path   | STRING    | NOT NULL                | Storage path on server             |
| file_size   | INTEGER   | NOT NULL                | File size in bytes                 |
| description | TEXT      | NULLABLE                | Version description/changelog      |
| uploaded_at | DATETIME  | DEFAULT CURRENT_TIME    | Upload timestamp                   |
| is_latest   | BOOLEAN   | DEFAULT FALSE           | Latest version flag                |

**Indexes**: 
- PRIMARY KEY on `id`
- UNIQUE INDEX on `version`

**Business Logic**:
- Only ONE firmware can have `is_latest = TRUE` at a time
- When new firmware is uploaded, previous `is_latest` is set to FALSE

---

## Relationships Summary

```
users (1) ──── (N) [future: device ownership]

devices (1) ──── (N) telemetry
  │
  └──> Each device has many telemetry records
       Cascade delete: removing device removes all telemetry

firmware (standalone)
  └──> No direct relationship, referenced by version string
```

## Data Flow

### Device Registration Flow
```sql
1. INSERT INTO devices (mac_address, name, mqtt_username, mqtt_password)
2. Generate unique MQTT credentials
3. Device appears in dashboard
```

### Telemetry Collection Flow
```sql
1. ESP32 publishes to MQTT
2. MQTT Subscriber receives message
3. INSERT INTO telemetry (device_id, voltage, current, power, timestamp)
4. Dashboard queries: SELECT * FROM telemetry WHERE device_id = ? ORDER BY timestamp DESC
```

### OTA Update Flow
```sql
1. INSERT INTO firmware (version, filename, file_path, file_size)
2. UPDATE firmware SET is_latest = FALSE WHERE is_latest = TRUE
3. UPDATE firmware SET is_latest = TRUE WHERE id = ?
4. UPDATE devices SET update_needed = TRUE WHERE firmware_version != ?
5. ESP32 queries: SELECT * FROM firmware WHERE is_latest = TRUE
```

## Sample Queries

### Get all online devices with latest telemetry
```sql
SELECT 
    d.id,
    d.name,
    d.mac_address,
    d.is_online,
    t.voltage,
    t.current,
    t.power,
    t.timestamp
FROM devices d
LEFT JOIN LATERAL (
    SELECT voltage, current, power, timestamp
    FROM telemetry
    WHERE device_id = d.id
    ORDER BY timestamp DESC
    LIMIT 1
) t ON TRUE
WHERE d.is_online = TRUE;
```

### Get devices needing update
```sql
SELECT 
    d.name,
    d.mac_address,
    d.firmware_version,
    f.version as latest_version
FROM devices d
CROSS JOIN firmware f
WHERE f.is_latest = TRUE
  AND d.firmware_version != f.version;
```

### Get telemetry history for device
```sql
SELECT 
    timestamp,
    voltage,
    current,
    power
FROM telemetry
WHERE device_id = ?
ORDER BY timestamp DESC
LIMIT 100;
```

### Get device statistics
```sql
SELECT 
    COUNT(*) as total_devices,
    SUM(CASE WHEN is_online THEN 1 ELSE 0 END) as online_devices,
    SUM(CASE WHEN update_needed THEN 1 ELSE 0 END) as devices_needing_update
FROM devices;
```

## Data Types by Database

### PostgreSQL (Current)
- INTEGER → `INTEGER`
- STRING → `VARCHAR`
- TEXT → `TEXT`
- FLOAT → `DOUBLE PRECISION`
- BOOLEAN → `BOOLEAN`
- DATETIME → `TIMESTAMP`

### Migration Considerations

If switching databases:
- **MySQL**: Change `BOOLEAN` to `TINYINT(1)`
- **SQLite**: All types work, but consider `INTEGER` for booleans
- **MongoDB**: Would require schema redesign (document-based)

## Performance Considerations

### Current Indexes
- ✅ Primary keys on all tables
- ✅ Unique indexes on `username`, `mac_address`, `mqtt_username`, `version`
- ✅ Index on `telemetry.timestamp` for time-series queries

### Recommended Additional Indexes (for scale)
```sql
CREATE INDEX idx_devices_online ON devices(is_online);
CREATE INDEX idx_devices_update_needed ON devices(update_needed);
CREATE INDEX idx_telemetry_device_timestamp ON telemetry(device_id, timestamp DESC);
```

### Partitioning Strategy (for large scale)
```sql
-- Partition telemetry by month
CREATE TABLE telemetry_2026_01 PARTITION OF telemetry
FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');
```

## Backup Strategy

### Tables by Priority
1. **Critical**: `devices` (device configuration)
2. **Important**: `firmware` (firmware versions)
3. **Important**: `users` (access control)
4. **Archivable**: `telemetry` (can be archived after 90 days)

### Backup Command
```bash
# Full backup
docker exec <postgres_container> pg_dump -U postgres mqtt_ota > backup_$(date +%Y%m%d).sql

# Devices only
docker exec <postgres_container> pg_dump -U postgres -t devices mqtt_ota > devices_backup.sql
```

## Data Retention Policy

Recommended for production:
- **telemetry**: Keep 90 days, then archive or aggregate
- **devices**: Keep forever (or until decommissioned)
- **firmware**: Keep all versions (disk space permitting)
- **users**: Keep forever

### Telemetry Cleanup Script
```sql
-- Delete telemetry older than 90 days
DELETE FROM telemetry 
WHERE timestamp < NOW() - INTERVAL '90 days';
```

## Security Considerations

### Sensitive Data
- `users.hashed_password` - ✅ Hashed with bcrypt
- `devices.mqtt_password` - ⚠️ Stored in plain text (needed for MQTT auth)

### Access Control
- Application-level access control via JWT tokens
- Database-level: Use separate user with limited permissions

### Recommended Database User Permissions
```sql
CREATE USER ems_app WITH PASSWORD 'secure_password';
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ems_app;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO ems_app;
-- No DROP, ALTER, or admin permissions
```
