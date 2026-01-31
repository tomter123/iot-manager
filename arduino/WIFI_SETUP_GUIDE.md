# ESP32 WiFi Captive Portal Setup Guide

## Overview

The ESP32 Power Meter now includes a **WiFi Captive Portal** for easy first-time setup. No need to hardcode WiFi credentials!

## How It Works

1. **First Boot** → ESP32 starts as WiFi Access Point
2. **Connect** → Join the ESP32's WiFi network from your phone/computer
3. **Configure** → Web page opens automatically to set WiFi credentials
4. **Connect** → Device restarts and joins your WiFi network
5. **Provision** → Device requests approval from server
6. **Approve** → Admin approves in dashboard
7. **Connected** → Device receives MQTT credentials and starts working

## Step-by-Step Instructions

### Step 1: Upload Firmware

1. Open `arduino_mqtt_provisioning/arduino_mqtt_provisioning.ino` in Arduino IDE
2. **No need to edit WiFi credentials!**
3. Optional: Update `backend_url` if your server IP is different
4. Upload to ESP32

### Step 2: First Boot - AP Mode

When the ESP32 boots with no WiFi configured:

**Serial Output:**
```
=== ESP32 Power Meter with Auto-Provisioning ===
Device MAC: AABBCCDDEEFF
No WiFi configured. Starting AP mode...

=== AP MODE STARTED ===
AP SSID: ESP32-PowerMeter
AP Password: 12345678
AP IP: 192.168.4.1
Web server started
```

### Step 3: Connect to ESP32 WiFi

**On your phone or computer:**

1. Open WiFi settings
2. Look for network: **ESP32-PowerMeter**
3. Password: **12345678**
4. Connect

### Step 4: Configure WiFi

**Automatic (Captive Portal):**
- Your device should automatically open the setup page
- If not, open browser and go to: **http://192.168.4.1**

**On the Setup Page:**

1. **WiFi Network** - Dropdown shows available networks (auto-scanned)
2. **Password** - Enter your WiFi password
3. **Backend Server** - Default: `http://192.168.1.100:8000` (update if needed)
4. Click **"Connect"**

**Page shows:**
```
✓ WiFi Configured!
Device will restart and connect to: YourWiFiName
Please wait 10 seconds...
```

### Step 5: Device Connects

ESP32 restarts and connects to your WiFi:

**Serial Output:**
```
Connecting to WiFi: YourWiFiName
.......
WiFi connected!
IP address: 192.168.1.123
Requesting provisioning...
⏳ Provisioning pending - waiting for admin approval
```

### Step 6: Admin Approval

**In Web Dashboard:**

1. Login at `http://your-server:3000`
2. Username: `admin` / Password: `admin`
3. Go to **"Provisioning"** tab
4. You'll see your device:
   ```
   Device-AABBCCDDEEFF
   MAC Address: AABBCCDDEEFF
   Requested: Just now
   ```
5. Click **"✓ Approve"**

**Alert shows:**
```
Device approved!

MQTT Username: device_abc123xyz456

The device will receive its credentials automatically.
```

### Step 7: Device Approved

**Within 5 seconds, Serial Output:**
```
⏰ Auto-checking approval status...
 APPROVED!
✓ Received MQTT credentials!
MQTT Broker: mqtt
MQTT Username: device_abc123xyz456
Connecting to MQTT broker...
connected!
Telemetry sent: {"voltage":230.5,"current":5.2,"power":1198.6}
Status sent: {"status":"online","private_ip":"192.168.1.123",...}
```

**In Dashboard "Devices" tab:**
- Device now shows as **"● Online"**
- Telemetry data displayed

## Required Libraries

Install via Arduino IDE Library Manager:

- **PubSubClient** (by Nick O'Leary)
- **ArduinoJson** (by Benoit Blanchon) v6.x
- **WebServer** (ESP32 built-in)
- **DNSServer** (ESP32 built-in)

## Customization

### Change AP Name/Password

Edit in code:
```cpp
const char* ap_ssid = "ESP32-PowerMeter";      // Your custom name
const char* ap_password = "12345678";           // Your custom password (min 8 chars)
```

### Change Backend Server

**Option 1:** Via captive portal web form during setup

**Option 2:** In code before uploading:
```cpp
const char* backend_url = "http://192.168.1.100:8000";  // Your server
```

## Reset to Factory

To clear all settings and start fresh:

**Method 1: Code**
```cpp
// Add to setup() temporarily:
EEPROM.write(ADDR_WIFI_CONFIGURED, 0);
EEPROM.write(ADDR_PROVISIONED, 0);
EEPROM.commit();
ESP.restart();
```

**Method 2: Arduino IDE**
- **Tools > Erase Flash > All Flash Contents**
- Re-upload firmware

## Troubleshooting

### Can't Find ESP32-PowerMeter WiFi

**Check:**
- ESP32 powered on
- Serial monitor shows "AP MODE STARTED"
- Wait 10 seconds after boot
- Make sure your device supports 2.4GHz WiFi

### Can't Access 192.168.4.1

**Try:**
- Type full URL: `http://192.168.4.1` (not https)
- Disable mobile data on phone
- Try different browser
- Check you're actually connected to ESP32-PowerMeter
- Restart ESP32 and try again

### WiFi Won't Connect

**Check:**
- WiFi is 2.4GHz (ESP32 doesn't support 5GHz)
- Password is correct (case-sensitive)
- WiFi network is available
- Router allows new devices

**Serial will show:**
```
Connecting to WiFi: YourNetwork
...........................
WiFi connection failed! Starting AP mode...
```

If this happens, device goes back to AP mode - try again.

### Device Stuck on "Pending"

**Check:**
- Backend server is running: `docker ps`
- Backend URL is correct
- Server is accessible from device's network
- Login to dashboard and manually approve

### No Telemetry After Approval

**Check:**
- MQTT broker running: `docker logs projekt_mqtt_ota-mqtt-1`
- Serial shows "connected!" to MQTT
- Device shows as "Online" in dashboard
- Try restarting device: `ESP.restart()`

## Security Notes

- **Default AP password is weak** - Change `ap_password` in code
- **WiFi credentials stored in EEPROM** - Encrypted storage not implemented
- **For production:** Use WPA2-Enterprise or implement credential encryption
- **Captive portal uses HTTP** - Not suitable for entering sensitive data over internet

## Network Diagram

```
[ESP32 First Boot]
       ↓
[AP Mode: ESP32-PowerMeter]
       ↓
[Phone/Computer Connects]
       ↓
[Opens 192.168.4.1]
       ↓
[Enters WiFi Credentials]
       ↓
[ESP32 Restarts]
       ↓
[Connects to Home WiFi]
       ↓
[Requests Provisioning from Server]
       ↓
[Admin Approves in Dashboard]
       ↓
[Device Gets MQTT Credentials]
       ↓
[Connects to MQTT Broker]
       ↓
[Sends Telemetry Data]
```

---

**Complete Setup Time:** ~2 minutes  
**User Action Required:** WiFi config + Admin approval  
**No Code Changes Needed:** ✓
