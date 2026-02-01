# Hiter Začetek - MQTT OTA Projekt

Sledite tem korakom za hitro namestitev in zagon vašega sistema za upravljanje energije.

## Pregled Postopka

1. Zagon Docker storitev
2. Dostop do spletne nadzorne plošče
3. Registracija nove naprave
4. Konfiguracija in nalaganje ESP32 vdelane programske opreme
5. Testiranje OTA posodobitev

## Korak 1: Zagon Storitev

```bash
# Preselite se v projektno mapo
cd projekt_mqtt_ota

# Zaženite vse storitve z Docker Compose
docker-compose up -d

# Preverite, ali vse storitve delujejo
docker ps
```

Videti bi morali 6 delujočih kontejnerjev:
- `mqtt` (Mosquitto MQTT posrednik)
- `db` (PostgreSQL)
- `backend` (FastAPI API)
- `mqtt-subscriber` (MQTT poslušalec)
- `frontend` (React nadzorna plošča)
- `caddy` (Reverse proxy)

## Korak 2: Dostop do Nadzorne Plošče

1. Odprite brskalnik in pojdite na: http://localhost
2. Kliknite "Register" in ustvarite uporabniški račun
3. Prijavite se z novimi poverilnicami

## Korak 3: Registracija Naprave

### 3.1 Pridobite MAC Naslov ESP32

Na vašem ESP32:
```cpp
// Dodajte v setup()
Serial.println(WiFi.macAddress());
```

Ali uporabite funkcijo v skici `arduino_mqtt_provisioning.ino` - ob zagonu izpiše MAC naslov na serijski monitor.

### 3.2 Registrirajte v Nadzorni Plošči

1. V spletni nadzorni plošči kliknite zavihek **"Devices"**
2. Kliknite gumb **"Add Device"**
3. Vnesite MAC naslov ESP32 (brez dvopičij, npr. `AABBCCDDEEFF`)
4. **Pomembno**: Shranite generirane MQTT poverilnice - prikazane bodo samo enkrat!
   - MQTT uporabniško ime (npr. `user_AABBCCDDEEFF`)
   - MQTT geslo (generirano, npr. `Kj9mP2xQ7...`)

## Korak 4: Konfiguracija ESP32

### 4.1 Odprite Arduino Skico

Poiščite skico na: `arduino/arduino_mqtt_provisioning/arduino_mqtt_provisioning.ino`

### 4.2 Namestite Zahtevane Knjižnice

V Arduino IDE pojdite na **Tools > Manage Libraries** in namestite:
- `PubSubClient` by Nick O'Leary
- `ArduinoJson` by Benoit Blanchon

Naslednje knjižnice so že vgrajene z ESP32 board package:
- WiFi
- HTTPClient
- WiFiClientSecure
- Update

### 4.3 Konfigurirajte Poverilnice

Uredite konfiguracijske spremenljivke v skici:

```cpp
// WiFi poverilnice
const char* ssid = "VAŠE_WIFI_IME";
const char* wifi_password = "VAŠE_WIFI_GESLO";

// MQTT poverilnice (iz nadzorne plošče)
const char* mqtt_user = "user_AABBCCDDEEFF";  // Iz koraka 3.2
const char* mqtt_pass = "Kj9mP2xQ7...";       // Iz koraka 3.2

// Strežniški naslovi
const char* mqtt_server = "192.168.1.198";    // IP vašega strežnika
const char* backend_url = "http://192.168.1.198"; // Caddy reverse proxy (brez porta)
```

**Pomembno**: 
- `mqtt_server` in `backend_url` naj kažeta na IP vašega računalnika, ki poganja Docker
- NE uporabljajte `localhost` ali `127.0.0.1` - to ne bo delovalo iz ESP32!
- Caddy reverse proxy posluša na portu 80, zato ni potreben ekspliciten port

### 4.4 Dodajte MQTT Poverilnice v Posrednika

```bash
# Najdite ime MQTT kontejnerja
docker ps | grep mosquitto

# Dodajte uporabnika in geslo
docker exec -it projekt_mqtt_ota-mqtt-1 mosquitto_passwd -b /mosquitto/config/passwords.txt user_AABBCCDDEEFF Kj9mP2xQ7...

# Ponovno naložite konfiguracija Mosquitto
docker exec -it projekt_mqtt_ota-mqtt-1 kill -HUP 1
```

Uporabite **točno uporabniško ime in geslo** iz koraka 3.2!

### 4.5 Naložite na ESP32

1. Povežite ESP32 preko USB
2. Izberite **Tools > Board > ESP32 Dev Module** (ali vašo ESP32 varianto)
3. Izberite **Tools > Port** in izberite ustrezen COM port
4. Kliknite **Upload** (puščica desno)
5. Odprite **Serial Monitor** (115200 baud) za preverjanje izpisov

## Korak 5: Preverjanje Povezljivosti

### 5.1 Serijski Izhod

Na serijskem monitorju bi morali videti:
```
Connecting to WiFi...
WiFi connected
IP address: 192.168.1.150
MAC Address: AA:BB:CC:DD:EE:FF
Connecting to MQTT...
Connected to MQTT
Publishing device info...
```

### 5.2 Nadzorna Plošča

1. Pojdite na http://localhost
2. V zavihku **"Devices"** bi morala vaša naprava pokazati:
   - Status: **Online** (zelena)
   - IP naslov
   - RSSI (signal WiFi)
   - Verzija vdelane programske opreme: `1.0.0`

### 5.3 Telemetrija

ESP32 bo pošiljal telemetrijo vsakih 5 sekund. Preverite:
1. Zavihek **"Devices"** naj prikazuje najnovejše vrednosti
2. Kliknite na ime naprave za podrobno vizualizacijo
3. Videli bi morali grafe za napetost, tok in moč

## Korak 6: Testiranje OTA Posodobitev

### 6.1 Pripravite Novo Vdelano Programsko Opremo

1. V Arduino IDE spremenite verzijo v skici:
   ```cpp
   const char* firmware_version = "1.1.0";  // Spremenjeno iz 1.0.0
   ```

2. Dodajte majhno spremembo (npr. telemetrijski interval):
   ```cpp
   unsigned long telemetry_interval = 3000;  // Spremenjeno iz 5000
   ```

3. Izvozite .bin datoteko:
   - **Sketch > Export Compiled Binary**
   - .bin datoteka bo shranjena v mapi skice
   - Poiščite `arduino_mqtt_provisioning.ino.esp32.bin`

### 6.2 Naložite Vdelano Programsko Opremo v Sistem

1. V nadzorni plošči pojdite na zavihek **"Firmware"**
2. Kliknite **"Upload Firmware"**
3. Izpolnite obrazec:
   - **Version**: `1.1.0`
   - **Description**: `Hitrejši telemetrijski interval`
   - **File**: Izberite .bin datoteko
   - ✓ **Set as Latest**: Označite
4. Kliknite **"Upload"**

### 6.3 Sprožite OTA Posodobitev

1. Pojdite nazaj na zavihek **"Devices"**
2. Poiščite vašo napravo
3. Kliknite gumb **🚀 Start OTA Window** (zelen)
4. Potrdite v dialogu

### 6.4 Spremljajte Proces OTA

**Na Serijskem Monitorju**:
```
OTA command received: start
Firmware URL: http://192.168.1.198/api/firmware/1/download
Starting OTA update...
Downloading firmware...
Update progress: 25%
Update progress: 50%
Update progress: 75%
Update progress: 100%
Update Success! Rebooting...
```

**V Nadzorni Plošči**:
- Status naprave se bo spremenil v **Updating...**
- Po ponovnem zagonu bo prikazal verzijo **1.1.0**
- Status se bo vrnil na **Online**

## Korak 7: Android Aplikacija (Opcijsko)

### 7.1 Namestitev

1. Odprite `android/` mapo v Android Studio
2. Počakajte na Gradle sinhronizacijo
3. Povežite Android napravo ali zaženite emulator
4. Kliknite **Run** (zelena puščica)

### 7.2 Prva Konfiguracija

1. Ob prvem zagonu vnesite:
   - **Server URL**: `http://IP_VAŠEGA_STREŽNIKA` (brez porta)
   - Primer: `http://192.168.1.198`
2. Prijavite se z vašimi poverilnicami iz spletne plošče
3. Videli boste seznam naprav in lahko jih upravljate

### 7.3 Funkcionalnosti

- Pregled statusa naprav
- Ogled telemetrije
- Odobritev provizioniranja (samo skrbniki)
- Prejem obvestil

## Skupne Težave in Rešitve

### ESP32 se ne Povezuje z WiFi

**Simptomi**: "Connecting to WiFi..." se ponavlja  
**Rešitev**:
- Preverite SSID in geslo
- Zagotovite, da je WiFi 2.4GHz (ESP32 ne podpira 5GHz)
- Preverite moč signala

### MQTT Povezava ne Uspe

**Simptomi**: "Failed to connect to MQTT, rc=-2"  
**Rešitev**:
```bash
# Preverite, ali MQTT teče
docker ps | grep mosquitto

# Preverite dnevnike
docker logs projekt_mqtt_ota-mqtt-1

# Ponovno dodajte poverilnice
docker exec -it projekt_mqtt_ota-mqtt-1 mosquitto_passwd -b /mosquitto/config/passwords.txt user_AABBCCDDEEFF geslo
docker exec -it projekt_mqtt_ota-mqtt-1 kill -HUP 1
```

### Naprava se ne Prikaže kot "Online"

**Rešitev**:
1. Preverite serijski izhod - ali se MQTT povezuje?
2. Preverite, ali deluje mqtt-subscriber:
   ```bash
   docker logs projekt_mqtt_ota-mqtt-subscriber-1
   ```
3. Preverite, ali je MAC naslov točen
4. Osvežite nadzorno ploščo (F5)

### OTA Posodobitev ne Uspe

**Simptomi**: "HTTP error" ali "Update failed"  
**Rešitev**:
- Preverite, ali je ESP32 lahko dostopen do `backend_url`
- Poskusite ping: `ping 192.168.1.198` iz računalnika
- Zagotovite, da je .bin datoteka veljavna (izvozite ponovno)
- Preverite dostopen prostor na ESP32 (vsaj 1.5MB)
- Preverite serijski izhod za specifične kode napak

### Brez Telemetrijskih Podatkov

**Rešitev**:
```bash
# Preverite mqtt-subscriber dnevnike
docker logs projekt_mqtt_ota-mqtt-subscriber-1 --tail 50

# Ročno se naročite na teme
docker exec -it projekt_mqtt_ota-mqtt-1 mosquitto_sub -h localhost -t "devices/#" -u admin -P admin123
```

Videti bi morali MQTT sporočila, ko jih ESP32 pošilja.

## Naslednji Koraki

Sedaj, ko je vaš sistem delujoč:

1. **Dodajte Senzorje**: Priključite senzorje napetosti/toka in posodobite kodo
2. **Prilagodite Intervale**: Spremenite telemetrijski interval glede na vaše potrebe
3. **Večkratne Naprave**: Registrirajte in povežite več ESP32 naprav
4. **Proizvodne Nastavitve**: Preglejte [DEPLOYMENT_CHECKLIST_SI.md](DEPLOYMENT_CHECKLIST_SI.md)
5. **Eksploracija API-ja**: Preverite http://localhost/docs za API dokumentacijo

## Uporabni URL-ji

- **Nadzorna Plošča**: http://localhost
- **API Docs**: http://localhost/docs
- **Health Check**: http://localhost/api/health

## Dobivanje Pomoči

Če naletite na težave:

1. Preverite serijski izhod ESP32
2. Preglejte dnevnike Docker kontejnerjev
3. Preverite omrežno povezljivost
4. Preglejte [README_SI.md](README_SI.md) za podrobnejšo dokumentacijo

---

**Čestitke! Vaš sistem je operativen! 🎉**
