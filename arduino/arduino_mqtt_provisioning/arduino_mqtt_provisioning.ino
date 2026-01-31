/*
 * ESP32 Power Meter Monitor with Auto-Provisioning, MQTT and OTA
 * 
 * Features:
 * - Auto-provisioning: Device requests approval from server
 * - Server provides unique MQTT credentials upon approval
 * - Credentials stored in EEPROM for persistence
 * - Reads voltage, current, and power from power meter
 * - Sends data via MQTT
 * - Supports OTA firmware updates
 */

#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <PubSubClient.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>
#include <Update.h>
#include <ArduinoJson.h>
#include <EEPROM.h>

// Backend API - UPDATE THIS!
const char* backend_url = "http://192.168.1.198:8000";  // Your backend server IP

// Device info
String mac_address;
const char* firmware_version = "1.0.0";

// WiFi credentials (stored in EEPROM)
String wifi_ssid = "";
String wifi_password = "";
bool wifi_configured = false;

// AP Mode settings
const char* ap_ssid = "ESP32-PowerMeter";
const char* ap_password = "12345678";
WebServer server(80);
DNSServer dnsServer;
const byte DNS_PORT = 53;
bool ap_mode = false;

// MQTT settings (will be received from server)
String mqtt_server = "";
int mqtt_port = 1883;
String mqtt_user = "";
String mqtt_pass = "";
bool provisioned = false;

// EEPROM addresses
#define EEPROM_SIZE 512
#define ADDR_WIFI_CONFIGURED 0
#define ADDR_WIFI_SSID 1
#define ADDR_WIFI_PASSWORD 101
#define ADDR_PROVISIONED 201
#define ADDR_MQTT_SERVER 202
#define ADDR_MQTT_USER 302
#define ADDR_MQTT_PASS 402

// MQTT topics (using MAC address)
String topic_telemetry;
String topic_status;
String topic_info;
String topic_ota;

// Timing
unsigned long lastTelemetry = 0;
unsigned long lastStatus = 0;
unsigned long lastProvisionCheck = 0;
const long telemetryInterval = 5000;        // 5 seconds
const long statusInterval = 30000;           // 30 seconds
const long provisionCheckInterval = 5000;    // 5 seconds (faster approval detection)
const long otaWindowMs = 300000;             // 5 minutes

// OTA state
String pending_firmware_url = "";
unsigned long ota_trigger_time = 0;
const long otaStartDelay = 2000;  // 2 seconds delay before starting OTA

// Public IP cache
String public_ip = "";
unsigned long lastPublicIpFetch = 0;
const long publicIpInterval = 600000; // 10 minutes

WiFiClient espClient;
PubSubClient client(espClient);

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("\n=== ESP32 Power Meter with Auto-Provisioning ===");

  // Seed randomness
  randomSeed(esp_random());
  
  // Initialize EEPROM
  EEPROM.begin(EEPROM_SIZE);
  
  // Get MAC address (WiFi station mode MAC)
  WiFi.mode(WIFI_STA);
  mac_address = WiFi.macAddress();
  mac_address.replace(":", "");
  Serial.print("Device MAC: ");
  Serial.println(mac_address);
  
  // Load WiFi credentials from EEPROM
  load_wifi_credentials();
  
  if (!wifi_configured || wifi_ssid == "") {
    Serial.println("No WiFi configured. Starting AP mode...");
    start_ap_mode();
    return; // Stay in AP mode
  }
  
  // Connect to WiFi
  setup_wifi();
  
  // Load provisioning data from EEPROM
  load_provisioning_data();
  
  if (provisioned) {
    Serial.println("Device is provisioned!");
    Serial.print("MQTT User: ");
    Serial.println(mqtt_user);
    
    // Setup MQTT
    setup_mqtt();
  } else {
    Serial.println("Device not provisioned. Requesting provisioning...");
    request_provisioning();
    
    // If still not provisioned after request (means pending), check status immediately
    if (!provisioned) {
      Serial.println("Checking provisioning status...");
      delay(2000); // Wait 2 seconds then check
      check_provisioning_status();
    }
  }
  
  Serial.println("Setup complete!");
}

void setup_wifi() {
  delay(10);
  Serial.print("Connecting to WiFi: ");
  Serial.println(wifi_ssid);
  
  WiFi.mode(WIFI_STA);
  WiFi.begin(wifi_ssid.c_str(), wifi_password.c_str());
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 30) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi connected!");
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nWiFi connection failed! Starting AP mode...");
    start_ap_mode();
  }
}

void setup_mqtt() {
  // Setup topics
  topic_telemetry = "devices/" + mac_address + "/telemetry";
  topic_status = "devices/" + mac_address + "/status";
  topic_info = "devices/" + mac_address + "/info";
  topic_ota = "devices/" + mac_address + "/ota";
  
  // Setup MQTT client
  client.setServer(mqtt_server.c_str(), mqtt_port);
  client.setCallback(mqtt_callback);
  
  // Connect to MQTT
  reconnect_mqtt();
  
  // Send initial status
  send_status(true);
  send_info();
}

void perform_ota_update(String firmware_url) {
  Serial.println("Starting OTA update from: " + firmware_url);
  
  HTTPClient http;
  http.setTimeout(20000);
  http.setFollowRedirects(HTTPC_STRICT_FOLLOW_REDIRECTS);

  if (firmware_url.startsWith("https://")) {
    WiFiClientSecure secureClient;
    secureClient.setInsecure();
    http.begin(secureClient, firmware_url);
  } else {
    http.begin(firmware_url);
  }
  int httpCode = http.GET();
  
  if (httpCode != HTTP_CODE_OK) {
    Serial.printf("HTTP GET failed, error: %s\n", http.errorToString(httpCode).c_str());
    http.end();
    return;
  }
  
  int contentLength = http.getSize();
  if (contentLength <= 0) {
    Serial.println("Content-Length not found or zero");
    http.end();
    return;
  }
  
  Serial.printf("Content-Length: %d bytes\n", contentLength);
  
  bool canBegin = Update.begin(contentLength);
  if (!canBegin) {
    Serial.println("Not enough space to begin OTA");
    http.end();
    return;
  }
  
  WiFiClient* stream = http.getStreamPtr();
  size_t written = Update.writeStream(*stream);
  
  if (written == contentLength) {
    Serial.println("Written : " + String(written) + " successfully");
  } else {
    Serial.println("Written only : " + String(written) + "/" + String(contentLength));
  }
  
  if (Update.end()) {
    if (Update.isFinished()) {
      Serial.println("OTA update successfully completed. Rebooting...");
      http.end();
      delay(1000);
      ESP.restart();
    } else {
      Serial.println("OTA update not finished");
    }
  } else {
    Serial.println("Error Occurred. Error #: " + String(Update.getError()));
  }
  
  http.end();
}

void mqtt_callback(char* topic, byte* payload, unsigned int length) {
  String message = "";
  for (unsigned int i = 0; i < length; i++) {
    message += (char)payload[i];
  }
  message.trim();

  if (String(topic) == topic_ota) {
    // Try parsing as JSON first
    StaticJsonDocument<512> doc;
    DeserializationError error = deserializeJson(doc, message);
    
    if (!error && doc.containsKey("command")) {
      String command = doc["command"].as<String>();
      if (command == "start" && doc.containsKey("firmware_url")) {
        pending_firmware_url = doc["firmware_url"].as<String>();
        ota_trigger_time = millis();
        Serial.println("OTA update scheduled. URL: " + pending_firmware_url);
        send_status(true);
      } else if (command == "stop") {
        pending_firmware_url = "";
        ota_trigger_time = 0;
        Serial.println("OTA update cancelled.");
        send_status(true);
      }
    } else {
      // Fallback: treat as plain text command
      if (message.equalsIgnoreCase("stop") || message.equalsIgnoreCase("disable")) {
        pending_firmware_url = "";
        ota_trigger_time = 0;
        Serial.println("OTA cancelled by command.");
        send_status(true);
      }
    }
  }
}

void load_provisioning_data() {
  // Check if provisioned
  provisioned = EEPROM.read(ADDR_PROVISIONED) == 1;
  
  if (provisioned) {
    // Load MQTT server
    mqtt_server = read_string_from_eeprom(ADDR_MQTT_SERVER, 100);
    
    // Load MQTT credentials
    mqtt_user = read_string_from_eeprom(ADDR_MQTT_USER, 100);
    mqtt_pass = read_string_from_eeprom(ADDR_MQTT_PASS, 100);
  }
}

void save_provisioning_data(String server, String user, String pass) {
  // Mark as provisioned
  EEPROM.write(ADDR_PROVISIONED, 1);
  
  // Save MQTT server
  write_string_to_eeprom(ADDR_MQTT_SERVER, server);
  
  // Save MQTT credentials
  write_string_to_eeprom(ADDR_MQTT_USER, user);
  write_string_to_eeprom(ADDR_MQTT_PASS, pass);
  
  EEPROM.commit();
  
  Serial.println("Provisioning data saved to EEPROM");
}

String read_string_from_eeprom(int addr, int maxLen) {
  String str = "";
  for (int i = 0; i < maxLen; i++) {
    char c = EEPROM.read(addr + i);
    if (c == 0) break;
    str += c;
  }
  return str;
}

void write_string_to_eeprom(int addr, String str) {
  for (int i = 0; i < str.length(); i++) {
    EEPROM.write(addr + i, str[i]);
  }
  EEPROM.write(addr + str.length(), 0); // Null terminator
}

// WiFi Configuration Functions
void load_wifi_credentials() {
  wifi_configured = EEPROM.read(ADDR_WIFI_CONFIGURED) == 1;
  
  if (wifi_configured) {
    wifi_ssid = read_string_from_eeprom(ADDR_WIFI_SSID, 100);
    wifi_password = read_string_from_eeprom(ADDR_WIFI_PASSWORD, 100);
  }
}

void save_wifi_credentials(String ssid, String password) {
  EEPROM.write(ADDR_WIFI_CONFIGURED, 1);
  write_string_to_eeprom(ADDR_WIFI_SSID, ssid);
  write_string_to_eeprom(ADDR_WIFI_PASSWORD, password);
  EEPROM.commit();
  Serial.println("WiFi credentials saved to EEPROM");
}

void start_ap_mode() {
  ap_mode = true;
  WiFi.mode(WIFI_AP);
  WiFi.softAP(ap_ssid, ap_password);
  
  Serial.println("\n=== AP MODE STARTED ===");
  Serial.print("AP SSID: ");
  Serial.println(ap_ssid);
  Serial.print("AP Password: ");
  Serial.println(ap_password);
  Serial.print("AP IP: ");
  Serial.println(WiFi.softAPIP());
  
  // Start DNS server for captive portal
  dnsServer.start(DNS_PORT, "*", WiFi.softAPIP());
  
  // Setup web server routes
  server.on("/", handleRoot);
  server.on("/scan", handleScan);
  server.on("/save", handleSave);
  server.onNotFound(handleRoot); // Captive portal redirect
  
  server.begin();
  Serial.println("Web server started");
  Serial.println("Connect to WiFi and go to: http://192.168.4.1");
}

void handleRoot() {
  String html = "<!DOCTYPE html><html><head>";
  html += "<meta name='viewport' content='width=device-width, initial-scale=1'>";
  html += "<style>";
  html += "body{font-family:Arial;max-width:500px;margin:50px auto;padding:20px;background:#f0f0f0;}";
  html += "h1{color:#667eea;text-align:center;}";
  html += ".card{background:white;padding:20px;border-radius:10px;box-shadow:0 2px 5px rgba(0,0,0,0.1);margin-bottom:20px;}";
  html += "select,input{width:100%;padding:10px;margin:10px 0;border:2px solid #ddd;border-radius:5px;box-sizing:border-box;}";
  html += "button{background:#667eea;color:white;padding:12px;border:none;border-radius:5px;width:100%;cursor:pointer;font-size:16px;}";
  html += "button:hover{background:#5568d3;}";
  html += ".info{color:#666;font-size:14px;text-align:center;}";
  html += "</style></head><body>";
  html += "<h1>🔌 ESP32 WiFi Setup</h1>";
  html += "<div class='card'>";
  html += "<p class='info'>Device MAC: " + mac_address + "</p>";
  html += "<form action='/save' method='POST'>";
  html += "<label>WiFi Network:</label>";
  html += "<select name='ssid' id='ssid'>";
  html += "<option value=''>Scanning...</option>";
  html += "</select>";
  html += "<label>Password:</label>";
  html += "<input type='password' name='password' placeholder='WiFi Password' required>";
  html += "<label>Backend Server:</label>";
  html += "<input type='text' name='backend' value='" + String(backend_url) + "' placeholder='http://192.168.1.100:8000'>";
  html += "<button type='submit'>Connect</button>";
  html += "</form></div>";
  html += "<script>";
  html += "fetch('/scan').then(r=>r.text()).then(d=>{document.getElementById('ssid').innerHTML=d;});";
  html += "</script></body></html>";
  
  server.send(200, "text/html", html);
}

void handleScan() {
  int n = WiFi.scanNetworks();
  String options = "";
  
  if (n == 0) {
    options = "<option value=''>No networks found</option>";
  } else {
    for (int i = 0; i < n; i++) {
      options += "<option value='" + WiFi.SSID(i) + "'>" + WiFi.SSID(i) + " (" + WiFi.RSSI(i) + " dBm)</option>";
    }
  }
  
  server.send(200, "text/html", options);
}

void handleSave() {
  String ssid = server.arg("ssid");
  String password = server.arg("password");
  
  if (ssid.length() > 0) {
    save_wifi_credentials(ssid, password);
    
    String html = "<!DOCTYPE html><html><head>";
    html += "<meta name='viewport' content='width=device-width, initial-scale=1'>";
    html += "<style>body{font-family:Arial;max-width:500px;margin:50px auto;padding:20px;text-align:center;}";
    html += "h1{color:#48bb78;}</style></head><body>";
    html += "<h1>✓ WiFi Configured!</h1>";
    html += "<p>Device will restart and connect to: <strong>" + ssid + "</strong></p>";
    html += "<p>Please wait 10 seconds...</p>";
    html += "</body></html>";
    
    server.send(200, "text/html", html);
    
    delay(2000);
    ESP.restart();
  } else {
    server.send(400, "text/html", "<h1>Error: SSID required</h1>");
  }
}

void request_provisioning() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi not connected!");
    return;
  }
  
  HTTPClient http;
  String url = String(backend_url) + "/api/provisioning/request?mac_address=" + mac_address;
  
  Serial.print("Requesting provisioning: ");
  Serial.println(url);
  
  http.begin(url);
  int httpCode = http.POST("");
  
  if (httpCode > 0) {
    String payload = http.getString();
    Serial.print("Response: ");
    Serial.println(payload);
    
    // Parse JSON response
    StaticJsonDocument<512> doc;
    DeserializationError error = deserializeJson(doc, payload);
    
    if (!error) {
      String status = doc["status"];
      
      if (status == "approved") {
        // Device already approved! Get credentials
        Serial.println("✓ Device approved!");
        
        mqtt_server = doc["mqtt_broker"].as<String>();
        mqtt_port = doc["mqtt_port"];
        mqtt_user = doc["mqtt_username"].as<String>();
        mqtt_pass = doc["mqtt_password"].as<String>();
        
        // Save to EEPROM
        save_provisioning_data(mqtt_server, mqtt_user, mqtt_pass);
        provisioned = true;
        
        // Setup MQTT
        setup_mqtt();
        
      } else if (status == "pending") {
        Serial.println("⏳ Provisioning pending - waiting for admin approval");
      } else {
        Serial.println("❌ Provisioning failed");
      }
    }
  } else {
    Serial.print("HTTP request failed: ");
    Serial.println(httpCode);
  }
  
  http.end();
}

void check_provisioning_status() {
  if (WiFi.status() != WL_CONNECTED) {
    return;
  }
  
  HTTPClient http;
  String url = String(backend_url) + "/api/provisioning/status/" + mac_address;
  
  Serial.print("Checking provisioning status...");
  
  http.begin(url);
  int httpCode = http.GET();
  
  if (httpCode == 200) {
    String payload = http.getString();
    
    StaticJsonDocument<512> doc;
    DeserializationError error = deserializeJson(doc, payload);
    
    if (!error) {
      String status = doc["status"];
      
      if (status == "approved") {
        Serial.println(" APPROVED!");
        Serial.println("✓ Received MQTT credentials!");
        
        mqtt_server = doc["mqtt_broker"].as<String>();
        mqtt_port = doc["mqtt_port"];
        mqtt_user = doc["mqtt_username"].as<String>();
        mqtt_pass = doc["mqtt_password"].as<String>();
        
        Serial.print("MQTT Broker: ");
        Serial.println(mqtt_server);
        Serial.print("MQTT Username: ");
        Serial.println(mqtt_user);
        
        // Save to EEPROM
        save_provisioning_data(mqtt_server, mqtt_user, mqtt_pass);
        provisioned = true;
        
        // Setup MQTT immediately
        Serial.println("Connecting to MQTT broker...");
        setup_mqtt();
        
      } else if (status == "pending") {
        Serial.println(" still pending (waiting for admin approval)");
      } else {
        Serial.println(" rejected by admin");
        // Device rejected, stop checking
        provisioned = false;
      }
    } else {
      Serial.println(" JSON parse error");
    }
  } else if (httpCode == 404) {
    Serial.println(" device not found (requesting again)");
    request_provisioning();
  } else {
    Serial.print(" HTTP error: ");
    Serial.println(httpCode);
  }
  
  http.end();
}

void reconnect_mqtt() {
  if (!provisioned) return;
  
  int attempts = 0;
  while (!client.connected() && attempts < 5) {
    Serial.print("Attempting MQTT connection...");
    
    String client_id = "ESP32_" + mac_address;
    
    if (client.connect(client_id.c_str(), mqtt_user.c_str(), mqtt_pass.c_str())) {
      Serial.println("connected!");
      if (topic_ota != "") {
        client.subscribe(topic_ota.c_str());
      }
      return;
    } else {
      Serial.print("failed, rc=");
      Serial.print(client.state());
      Serial.println(" retrying in 5 seconds");
      delay(5000);
      attempts++;
    }
  }
}

void send_telemetry() {
  if (!provisioned || !client.connected()) return;
  
  // Read voltage and current from power meter
  float voltage = read_voltage();
  float current = read_current();
  float power = voltage * current;
  
  // Create JSON payload
  StaticJsonDocument<200> doc;
  doc["voltage"] = voltage;
  doc["current"] = current;
  doc["power"] = power;
  doc["timestamp"] = millis();
  
  String payload;
  serializeJson(doc, payload);
  
  // Publish to MQTT
  if (client.publish(topic_telemetry.c_str(), payload.c_str())) {
    Serial.print("Telemetry sent: ");
    Serial.println(payload);
  } else {
    Serial.println("Failed to send telemetry");
  }
}

void send_status(bool is_online) {
  if (!provisioned || !client.connected()) return;

  if (public_ip == "" || millis() - lastPublicIpFetch >= publicIpInterval) {
    public_ip = fetch_public_ip();
    lastPublicIpFetch = millis();
  }
  
  StaticJsonDocument<200> doc;
  doc["status"] = is_online ? "online" : "offline";
  doc["private_ip"] = WiFi.localIP().toString();
  doc["public_ip"] = public_ip;
  doc["rssi"] = WiFi.RSSI();
  doc["ota"] = (pending_firmware_url != "") ? "pending" : "idle";
  
  String payload;
  serializeJson(doc, payload);
  
  client.publish(topic_status.c_str(), payload.c_str(), true); // Retained message
  Serial.print("Status sent: ");
  Serial.println(payload);
}

void send_info() {
  if (!provisioned || !client.connected()) return;

  if (public_ip == "" || millis() - lastPublicIpFetch >= publicIpInterval) {
    public_ip = fetch_public_ip();
    lastPublicIpFetch = millis();
  }
  
  StaticJsonDocument<300> doc;
  doc["mac"] = mac_address;
  doc["firmware"] = firmware_version;
  doc["private_ip"] = WiFi.localIP().toString();
  doc["public_ip"] = public_ip;
  doc["rssi"] = WiFi.RSSI();
  
  String payload;
  serializeJson(doc, payload);
  
  client.publish(topic_info.c_str(), payload.c_str(), true);
  Serial.print("Info sent: ");
  Serial.println(payload);
}

float read_voltage() {
  // Simulate household voltage (230V ± 10V)
  long v = random(2200, 2410); // 220.0V to 241.0V
  return v / 10.0;
}

float read_current() {
  // Simulate household current (0.2A to 16.0A)
  long c = random(2, 161); // 0.2A to 16.1A
  return c / 10.0;
}

String fetch_public_ip() {
  if (WiFi.status() != WL_CONNECTED) {
    return "";
  }

  HTTPClient http;
  http.begin("http://api.ipify.org");
  int httpCode = http.GET();
  String ip = "";

  if (httpCode == 200) {
    ip = http.getString();
  }

  http.end();
  return ip;
}


void loop() {
  unsigned long currentMillis = millis();
  
  // Handle AP mode
  if (ap_mode) {
    dnsServer.processNextRequest();
    server.handleClient();
    delay(10);
    return;
  }
  
  // If not provisioned, check status periodically
  if (!provisioned) {
    if (currentMillis - lastProvisionCheck >= provisionCheckInterval) {
      lastProvisionCheck = currentMillis;
      Serial.println("⏰ Auto-checking approval status...");
      check_provisioning_status();
    }
    delay(100);
    return;
  }
  
  // Maintain MQTT connection
  if (!client.connected()) {
    reconnect_mqtt();
  }
  client.loop();
  
  // Send telemetry
  if (currentMillis - lastTelemetry >= telemetryInterval) {
    lastTelemetry = currentMillis;
    send_telemetry();
  }
  
  // Send status
  if (currentMillis - lastStatus >= statusInterval) {
    lastStatus = currentMillis;
    send_status(true);
  }
  
  // Handle pending OTA update
  if (pending_firmware_url != "" && ota_trigger_time > 0) {
    if (currentMillis - ota_trigger_time >= otaStartDelay) {
      String url = pending_firmware_url;
      pending_firmware_url = "";
      ota_trigger_time = 0;
      perform_ota_update(url);
    }
  }
  
  delay(100);
}
