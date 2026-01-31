# ESP32 Power Meter Monitor - Arduino Setup

## Required Libraries

Install these libraries in Arduino IDE via **Tools → Manage Libraries**:

1. **PubSubClient** by Nick O'Leary
   - Version: 2.8 or higher
   - For MQTT communication

2. **ArduinoJson** by Benoit Blanchon
   - Version: 6.x
   - For JSON parsing and creation

## Built-in Libraries (Already included with ESP32 board)

- WiFi - For WiFi connectivity
- HTTPClient - For HTTP requests (OTA)
- Update - For OTA firmware updates
- ESP - For chip information

## Installing ESP32 Board Support

If you haven't installed ESP32 support in Arduino IDE:

1. Open Arduino IDE
2. Go to **File → Preferences**
3. Add to "Additional Boards Manager URLs":
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
4. Go to **Tools → Board → Boards Manager**
5. Search for "ESP32"
6. Install "esp32 by Espressif Systems"

## Board Selection

- **Board**: ESP32 Dev Module (or your specific board)
- **Upload Speed**: 921600
- **CPU Frequency**: 240MHz
- **Flash Frequency**: 80MHz
- **Flash Mode**: QIO
- **Flash Size**: 4MB (32Mb) - adjust based on your board
- **Partition Scheme**: Default 4MB with spiffs (1.2MB APP/1.5MB SPIFFS)
- **Core Debug Level**: None (or Info for debugging)
- **Port**: Select your COM port

## Hardware Connections

### Voltage Sensor
- Connect to GPIO 34 (VOLTAGE_PIN)
- Adjust scaling in code based on your sensor

### Current Sensor
- Connect to GPIO 35 (CURRENT_PIN)
- Adjust scaling in code based on your sensor

### Example Sensors

**Voltage Sensor Options:**
- ZMPT101B AC Voltage Sensor (0-250V)
- Voltage divider circuit

**Current Sensor Options:**
- ACS712 Current Sensor (5A, 20A, 30A variants)
- SCT-013 Current Transformer

## Calibration

After hardware setup, calibrate the sensors:

1. Measure actual voltage/current with a multimeter
2. Compare with ESP32 readings
3. Adjust scaling factors in code:

```cpp
// In read_voltage() function
float voltage = (raw / 4095.0) * 3.3 * SCALE_FACTOR;

// In read_current() function
float current = (raw / 4095.0) * 3.3 * SCALE_FACTOR;
```

## Compiling the Sketch

1. Open `arduino_mqtt_provisioning/arduino_mqtt_provisioning.ino`
2. Configure all settings (WiFi, MQTT, Backend URL)
3. Click **Verify** to compile
4. Click **Upload** to flash to ESP32

## Serial Monitor

After uploading, open Serial Monitor (115200 baud) to see:
- WiFi connection status
- MQTT connection status
- Telemetry data being sent
- OTA update progress
- Any errors

## Troubleshooting

### Compilation Errors

**"PubSubClient.h: No such file or directory"**
- Install PubSubClient library

**"ArduinoJson.h: No such file or directory"**
- Install ArduinoJson library

### Upload Errors

**"Failed to connect"**
- Check USB cable
- Try lower upload speed (115200)
- Press and hold BOOT button during upload

**"Not enough space"**
- Choose partition scheme with larger APP space
- Reduce sketch size

### Runtime Issues

**WiFi not connecting**
- Double-check SSID and password
- Ensure 2.4GHz WiFi (ESP32 doesn't support 5GHz)
- Check WiFi signal strength

**MQTT connection failed**
- Verify MQTT credentials
- Check MQTT broker is accessible
- Ensure credentials added to Mosquitto (see QUICKSTART.md)

**OTA fails**
- Ensure enough flash space for new firmware
- Check backend URL is correct
- Verify network connectivity

## Firmware Size

Typical compiled firmware size: ~1MB
Ensure your partition scheme has at least 1.5MB for APP to allow OTA updates.

## Power Requirements

ESP32 power consumption:
- Active (WiFi on): ~160-260mA
- Sleep mode: ~10-150mA (not implemented in this version)

Use appropriate power supply:
- Minimum: 5V 500mA
- Recommended: 5V 1A
- Via USB or external regulator

## Testing

Before deploying:

1. **WiFi Test**: Check connection is stable
2. **MQTT Test**: Verify data appears in dashboard
3. **Sensor Test**: Compare readings with multimeter
4. **OTA Test**: Upload new firmware via dashboard
5. **Reliability Test**: Run for 24+ hours

## Production Deployment

For production use:

1. Add watchdog timer
2. Implement deep sleep for battery operation
3. Add error recovery mechanisms
4. Use fixed IP address if needed
5. Add local data buffering for network failures
6. Implement certificate validation for HTTPS/MQTTS
7. Add physical reset button
8. Enclose in appropriate case with ventilation

## Safety Warning

⚠️ **Working with AC Power**

This system may measure high AC voltages. Follow safety precautions:
- Never work on live circuits
- Use isolated sensors (e.g., transformers)
- Ensure proper grounding
- Use appropriate enclosure
- Follow local electrical codes
- Consider consulting a licensed electrician

---

For more information, see the main [README.md](../README.md) and [QUICKSTART.md](../QUICKSTART.md).
