#!/bin/bash
set -e

# Wait for database to be ready
echo "Waiting for database..."
sleep 3

# Run database migration
echo "Running database migration..."
python /app/migrate_db.py

# Run provisioning migration
echo "Running provisioning migration..."
python /app/migrate_provisioning.py

# Run device IP migration
echo "Running device IP migration..."
python /app/migrate_device_ips.py

# Run admin initialization
echo "Initializing admin user..."
python /app/init_admin.py

# Sync device MQTT credentials to Mosquitto
echo "Syncing device MQTT credentials..."
python /app/sync_mqtt_credentials.py || true

# Start the API server
echo "Starting API server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
