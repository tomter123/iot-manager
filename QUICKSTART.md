# Quick Start Guide - EMS System

## 🚀 15-Minute Setup

### Step 1: Start the System (2 min)

```bash
cd projekt_mqtt_ota
docker-compose up -d
```

Wait for all containers to start. Check status:
```bash
docker-compose ps
```

All services should show "Up" status.

### Step 2: Access Dashboard (1 min)

1. Open browser: http://localhost
2. Click "Register"
3. Create account: username + password
4. Click "Login"

### Step 3: Register Your First Device (3 min)

1. In dashboard, click **"+ Add Device"**
2. Enter MAC address of your ESP32
   - Format: `AA:BB:CC:DD:EE:FF` or `AABBCCDDEEFF`
   - Find it: Run simple ESP32 sketch with `WiFi.macAddress()`
3. Click **"Add"**
4. **IMPORTANT**: Copy the displayed MQTT credentials:
   - Username: `device_xxxxx`
   - Password: `xxxxxxxxxxxxxxxx`
   
   ⚠️ Save these! You'll need them for ESP32 configuration.

### Step 4: Add Device to MQTT Broker (2 min)

Open terminal and run:

```bash
# Get MQTT container name
docker ps | grep mosquitto

# Add credentials (replace with your values)
docker exec -it <container_name> mosquitto_passwd -b /mosquitto/config/passwords.txt device_xxxxx your_password

# Reload Mosquitto
docker exec -it <container_name> kill -HUP 1
```

Or use the one-liner:
```bash
CONTAINER=$(docker ps --filter "ancestor=eclipse-mosquitto:2.0" --format "{{.Names}}")
docker exec -it $CONTAINER mosquitto_passwd -b /mosquitto/config/passwords.txt YOUR_USERNAME YOUR_PASSWORD
docker exec -it $CONTAINER kill -HUP 1
```

### Step 5: Configure ESP32 (5 min)

1. Open Arduino IDE
2. Install libraries:
   - Go to **Tools → Manage Libraries**
   - Install: `PubSubClient`, `ArduinoJson`

3. Open: `arduino/arduino_mqtt_provisioning/arduino_mqtt_provisioning.ino`

4. Update these lines:
```cpp
// WiFi
const char* ssid = "YourWiFiName";
const char* wifi_password = "YourWiFiPassword";

// MQTT - Use credentials from Step 3
const char* mqtt_server = "192.168.1.XXX";  // Your computer's IP
const char* mqtt_user = "device_xxxxx";     // From Step 3
const char* mqtt_pass = "xxxxxxxxxxxxxxxx"; // From Step 3

// Backend (Caddy reverse proxy)
const char* backend_url = "http://192.168.1.XXX";  // Your computer's IP
```

5. Find your computer's IP:
   - Windows: `ipconfig` (look for IPv4)
   - Linux/Mac: `ifconfig` or `ip addr`

6. Select **Board: ESP32 Dev Module**
7. Click **Upload**

### Step 6: Watch It Work! (2 min)

1. Open Serial Monitor (115200 baud)
2. Watch ESP32 connect and send data
3. Go back to dashboard
4. Device should show **● Online** with green indicator
5. Click on the device to see:
   - Real-time voltage, current, power
   - Device status and IP
   - Telemetry history

## 🎉 Success!

Your ESP32 is now:
- ✅ Sending telemetry data every 5 seconds
- ✅ Reporting status every 30 seconds
- ✅ Ready for device-triggered OTA updates

## 📤 Uploading Firmware + Triggering OTA

To perform OTA updates:

1. In Arduino IDE:
   - Go to **Sketch → Export compiled Binary**
   - Find the `.bin` file in sketch folder

2. In Dashboard:
   - Click **"Firmware"** tab
   - Upload the `.bin` file
   - Enter version: `1.0.1`
   - (Optional) mark as **latest**

3. Trigger OTA:
   - Go to **Devices** → select a device
   - Click **Start OTA Window**
   - Device downloads firmware from the server and updates itself

## 🔧 Troubleshooting

### Device shows Offline
- Check ESP32 serial monitor for errors
- Verify MQTT credentials were added (Step 4)
- Ping MQTT broker IP from your network

### No telemetry data
- Check "MQTT Subscriber" container is running:
  ```bash
  docker logs projekt_mqtt_ota-mqtt-subscriber-1
  ```

### Can't access dashboard
- Ensure port 3000 is not blocked
- Check containers: `docker-compose ps`
- View logs: `docker-compose logs`

## 📊 System URLs

- **Dashboard**: http://localhost
- **API Docs**: http://localhost/docs
- **Backend Health**: http://localhost/api/health
- **PostgreSQL**: localhost:5432
- **MQTT Broker**: localhost:1883

## 🔐 Default Credentials

**MQTT Admin** (for backend subscriber):
- Username: `admin`
- Password: `admin123`

⚠️ Change these in production!

## 📱 Android App

The Android app in `android/` folder can be developed to:
- View device status on mobile
- Receive notifications
- Control devices remotely

## 🆘 Need Help?

Check:
1. [Full Documentation](README.md)
2. Container logs: `docker-compose logs -f`
3. API documentation: http://localhost/docs
4. MQTT test: `mosquitto_sub -h localhost -t 'devices/#' -u admin -P admin123`

## 🎯 Next Steps

1. **Add more devices**: Repeat Steps 3-5 for each ESP32
2. **Calibrate sensors**: Adjust scaling factors in Arduino code
3. **Custom dashboard**: Modify `frontend/src/App.jsx`
4. **Add features**: Alerts, notifications, data export
5. **Production deployment**: Enable HTTPS, strong passwords, SSL/TLS

---

Happy monitoring! 🔌⚡📊
