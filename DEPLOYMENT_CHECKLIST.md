# Deployment Checklist

## Pre-Deployment

### System Requirements
- [ ] Docker installed (version 20.10+)
- [ ] Docker Compose installed (version 2.0+)
- [ ] Minimum 2GB RAM available
- [ ] Minimum 10GB disk space
- [ ] Network access to MQTT broker (port 1883)
- [ ] Web browser for dashboard access

### ESP32 Requirements
- [ ] ESP32 development board
- [ ] Arduino IDE with ESP32 support
- [ ] Required libraries installed (PubSubClient, ArduinoJson)
- [ ] Voltage sensor connected
- [ ] Current sensor connected
- [ ] USB cable for programming
- [ ] 5V power supply

## Initial Setup

### 1. Clone and Start Services
- [ ] Clone/download project
- [ ] Navigate to project directory
- [ ] Run `docker-compose up -d`
- [ ] Verify all containers are running: `docker-compose ps`
- [ ] Check logs for errors: `docker-compose logs`

### 2. Access Dashboard
- [ ] Open http://localhost
- [ ] Register admin user account
- [ ] Login successfully
- [ ] Verify UI loads correctly

### 3. Register First Device
- [ ] Click "Add Device"
- [ ] Enter ESP32 MAC address
- [ ] Save MQTT credentials (username & password)
- [ ] Device appears in list

### 4. Configure MQTT Broker
- [ ] Run mqtt_credentials script (Windows: .bat, Linux/Mac: .sh)
- [ ] Add device credentials to Mosquitto
- [ ] Reload Mosquitto configuration
- [ ] Verify credentials added: check passwords.txt

### 5. Configure ESP32
- [ ] Open arduino_mqtt_provisioning.ino in Arduino IDE
- [ ] Update WiFi credentials (SSID & password)
- [ ] Update MQTT server IP address
- [ ] Update MQTT username & password (from Step 3)
- [ ] Update backend URL (http://YOUR_SERVER_IP)
- [ ] Adjust firmware version if needed
- [ ] Select ESP32 board
- [ ] Compile sketch (verify no errors)
- [ ] Upload to ESP32

### 6. Verify Operation
- [ ] Open Serial Monitor (115200 baud)
- [ ] ESP32 connects to WiFi
- [ ] ESP32 connects to MQTT
- [ ] Telemetry data sent every 5 seconds
- [ ] Status updates sent every 30 seconds
- [ ] Device shows "Online" in dashboard
- [ ] Telemetry data appears in dashboard
- [ ] Voltage, current, power values are reasonable

## Testing

### Basic Functionality
- [ ] Device status updates correctly
- [ ] Telemetry data is accurate
- [ ] Dashboard refreshes automatically
- [ ] Device can be selected to view details
- [ ] Telemetry history displays correctly

### OTA Testing
- [ ] Export compiled binary from Arduino IDE
- [ ] Upload firmware via dashboard (Firmware tab)
- [ ] Firmware appears in firmware list
- [ ] Trigger OTA from device detail (Start OTA Window)
- [ ] ESP32 downloads firmware
- [ ] ESP32 installs firmware
- [ ] ESP32 reboots with new version
- [ ] New version shows in dashboard

### Multi-Device Testing
- [ ] Register second device
- [ ] Add MQTT credentials for second device
- [ ] Upload firmware to second ESP32
- [ ] Both devices show online
- [ ] Both devices send telemetry
- [ ] Can switch between devices in dashboard

### Error Handling
- [ ] Device offline detection (unplug ESP32)
- [ ] Device reconnection (plug back in)
- [ ] Network interruption handling
- [ ] Invalid credentials handling

## Production Hardening

### Security
- [ ] Change database password in docker-compose.yml
- [ ] Change SECRET_KEY in docker-compose.yml
- [ ] Change MQTT admin credentials
- [ ] Update mosquitto passwords.txt
- [ ] Remove default/test accounts
- [ ] Enable HTTPS for web interface (optional)
- [ ] Enable TLS for MQTT (port 8883)
- [ ] Configure firewall rules
- [ ] Disable unnecessary ports
- [ ] Use strong passwords for all accounts

### Configuration
- [ ] Set proper firmware version in ESP32
- [ ] Configure correct sensor calibration
- [ ] Set appropriate telemetry intervals
- [ ] Configure OTA check interval
- [ ] Set proper timezone settings
- [ ] Configure log levels
- [ ] Set resource limits in docker-compose

### Monitoring
- [ ] Set up container monitoring
- [ ] Configure log rotation
- [ ] Set up database backups
- [ ] Configure alerting (device offline, errors)
- [ ] Monitor disk space
- [ ] Monitor memory usage
- [ ] Monitor network traffic

### Backup
- [ ] Database backup script created
- [ ] Firmware backup script created
- [ ] Configuration files backed up
- [ ] Test restore procedure
- [ ] Schedule automatic backups
- [ ] Off-site backup storage configured

### Documentation
- [ ] Document network topology
- [ ] Document IP addresses
- [ ] Document credentials (securely!)
- [ ] Create operational runbook
- [ ] Document troubleshooting steps
- [ ] Create disaster recovery plan

## Post-Deployment

### Week 1
- [ ] Monitor logs daily
- [ ] Check device connectivity
- [ ] Verify telemetry accuracy
- [ ] Monitor resource usage
- [ ] Address any errors/warnings

### Month 1
- [ ] Review system performance
- [ ] Optimize database queries
- [ ] Adjust monitoring thresholds
- [ ] Plan capacity upgrades if needed
- [ ] Update documentation with learnings

### Ongoing
- [ ] Regular security updates
- [ ] Firmware updates as needed
- [ ] Database maintenance
- [ ] Log review and cleanup
- [ ] Performance optimization

## Troubleshooting Reference

### Container Issues
```bash
# Check all containers
docker-compose ps

# View logs
docker-compose logs -f [service]

# Restart service
docker-compose restart [service]

# Rebuild container
docker-compose up -d --build [service]
```

### Database Issues
```bash
# Access database
docker exec -it <postgres_container> psql -U postgres -d mqtt_ota

# Check tables
\dt

# View devices
SELECT * FROM devices;
```

### MQTT Issues
```bash
# Test MQTT connection
mosquitto_sub -h localhost -t 'devices/#' -u admin -P admin123

# Check MQTT logs
docker logs <mqtt_container>

# Restart MQTT
docker-compose restart mqtt
```

### ESP32 Issues
- Check Serial Monitor for errors
- Verify WiFi connection
- Verify MQTT credentials
- Check sensor connections
- Verify power supply
- Try re-uploading firmware

## Success Criteria

System is ready for production when:
- [ ] All containers running stable for 24+ hours
- [ ] All devices online and reporting
- [ ] No errors in logs
- [ ] Telemetry data accurate
- [ ] OTA updates working
- [ ] Dashboard accessible and responsive
- [ ] All security measures implemented
- [ ] Backups configured and tested
- [ ] Monitoring and alerts configured
- [ ] Documentation complete

## Support Resources

- Project README: [README.md](README.md)
- Quick Start: [QUICKSTART.md](QUICKSTART.md)
- Structure: [STRUCTURE.md](STRUCTURE.md)
- Arduino Guide: [arduino/README.md](arduino/README.md)
- MQTT Guide: [mosquitto/README.md](mosquitto/README.md)
- API Docs: http://localhost/docs

## Emergency Contacts

- System Administrator: _______________
- Network Administrator: _______________
- Electrician (if AC issues): _______________
- On-Call Support: _______________

---

**Last Updated**: [Current Date]
**Version**: 1.0.0
**Deployed By**: _______________
**Deployment Date**: _______________
