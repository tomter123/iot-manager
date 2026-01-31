# Mosquitto MQTT Broker Configuration

## Adding Device Credentials

When you create a new device in the system, it gets unique MQTT credentials. To add these to Mosquitto:

1. Get the MQTT container name:
```bash
docker ps | grep mosquitto
```

2. Add the device credentials:
```bash
docker exec -it <container_name> mosquitto_passwd -b /mosquitto/config/passwords.txt <username> <password>
```

3. Reload Mosquitto configuration:
```bash
docker exec -it <container_name> kill -HUP 1
```

## Auto-sync Script

You can create a script to automatically sync device credentials from the database to Mosquitto. This would run periodically or when devices are created.

## Initial Setup

The admin credentials are already set in passwords.txt for the backend subscriber service.
- Username: admin
- Password: admin123

**Change these in production!**
