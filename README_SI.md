# Sistem za Upravljanje Energije (EMS) - MQTT OTA Projekt

## Pregled

Celovit sistem za upravljanje energije za nadzor ESP32 merilnikov moči z OTA (Over-The-Air) posodobitvami vdelane programske opreme, MQTT telemetrijo in spletnim nadzornim panelom.

## Funkcionalnosti

### 🔌 Upravljanje Naprav
- Registracija in upravljanje ESP32 naprav
- Unikatne MQTT poverilnice za vsako napravo
- Spremljanje statusa naprav v realnem času (povezano/nepovezano)
- Sledenje informacij naprav (MAC naslov, IP, verzija vdelane programske opreme)

### 📊 Spremljanje Telemetrije
- Spremljanje napetosti, toka in moči v realnem času
- Shranjevanje in vizualizacija zgodovinskih podatkov
- 5-sekundni intervali telemetrije
- Nadzorna plošča z meritvami v živo

### 🔄 OTA Posodobitve Vdelane Programske Opreme (HTTP, sproženo na napravi)
- Nalaganje in upravljanje vdelane programske opreme (.bin)
- Zgodovina verzij vdelane programske opreme + označba "najnovejše"
- Sprožitev OTA za specifično napravo preko MQTT
- ESP32 prenese vdelano programsko opremo s strežnika (HTTP)
- Avtomatska namestitev in ponovni zagon

### 🔐 Varnost
- MQTT avtentikacija za vsako napravo
- Varno generiranje gesel
- Uporabniška avtentikacija za nadzorno ploščo
- MQTT posrednik z zaščito z geslom

### 🎯 Spletna Nadzorna Plošča
- Pregled naprav s statusom
- Vizualizacija telemetrije v realnem času
- Nalaganje in upravljanje vdelane programske opreme
- Registracija naprav s poverilnicami

### 📱 Android Mobilna Aplikacija
- Nadzor naprav na mobilnih napravah
- Prikaz statusa naprave
- Odobritev provizioniranja (samo za skrbnike)
- Varno shranjevanje poverilnic

## Arhitektura

```
┌─────────────┐     MQTT      ┌──────────────┐
│   ESP32     │◄─────────────►│  Mosquitto   │
│ Merilnik    │               │ MQTT Posrednik│
└─────────────┘               └──────┬───────┘
                                     │
                              ┌──────▼──────────┐
                              │ MQTT Naročnik   │
                              │   (Backend)     │
                              └──────┬──────────┘
                                     │
┌─────────────┐               ┌─────▼──────┐      ┌──────────┐
│   Spletna   │◄─────────────►│  FastAPI   │◄────►│PostgreSQL│
│   Plošča    │   REST API    │  Backend   │      │  Baza    │
└─────────────┘               └────────────┘      └──────────┘
       ▲
       │
┌──────┴──────┐
│   Android   │
│  Aplikacija │
└─────────────┘
```

## Tehnološki Sklad

### Backend
- **Python 3.11** - Programski jezik
- **FastAPI** - REST API framework
- **SQLAlchemy** - ORM za bazo podatkov
- **Paho-MQTT** - MQTT klient
- **PostgreSQL 15** - Baza podatkov
- **Uvicorn** - ASGI strežnik

### Frontend
- **React 18** - JavaScript knjižnica
- **Vite** - Build orodje
- **CSS3** - Styling

### Android App
- **Kotlin 1.9.0** - Programski jezik
- **Android SDK 34** - Target SDK
- **Android SDK 24** - Minimum SDK (Android 7.0+)
- **Gradle 8.5** - Build sistem
- **Android Gradle Plugin 8.2.2**

#### Android Knjižnice:
- **AndroidX Core KTX 1.12.0** - Kotlin razširitve
- **Material Design 1.11.0** - UI komponente
- **Navigation 2.7.6** - Navigacija med zasloni
- **Retrofit 2.9.0** - HTTP klient
- **OkHttp 4.12.0** - Omrežna komunikacija
- **Coroutines 1.7.3** - Asinhrono programiranje
- **ViewModel & LiveData 2.6.2** - Arhitekturne komponente
- **Security Crypto** - Šifriranje SharedPreferences

### IoT Naprave
- **ESP32** - Mikrokrmilnik
- **Arduino IDE** - Razvojno okolje
- **ArduinoJson** - JSON manipulacija
- **PubSubClient** - MQTT knjižnica
- **WiFiClientSecure** - HTTPS podpora
- **Update.h** - OTA funkcionalnost

### Deployment
- **Docker** - Kontejnerizacija
- **Docker Compose** - Orkestracija
- **Caddy 2** - Reverse proxy (HTTP, port 80)
- **Eclipse Mosquitto 2.0** - MQTT posrednik

## Začetek Uporabe

### Predpogoji

- Docker in Docker Compose
- ESP32 razvojna plošča
- Senzorji za merilnik moči (napetost in tok)
- Arduino IDE s podporo za ESP32
- (Opcijsko) Android Studio za mobilno aplikacijo

### Namestitev

1. **Klonirajte repozitorij**
```bash
git clone <repository-url>
cd projekt_mqtt_ota
```

2. **Zaženite storitve**
```bash
docker-compose up -d
```

To bo zagnalo:
- PostgreSQL podatkovna baza (port 5432)
- Mosquitto MQTT posrednik (port 1883)
- FastAPI backend (port 8000, interno)
- MQTT naročniška storitev
- React frontend (port 3000, interno)
- Caddy reverse proxy (port 80, javni vstop)

3. **Dostopajte do nadzorne plošče**
- Odprite http://localhost
- Registrirajte nov uporabniški račun
- Prijavite se za dostop do plošče

### Nastavitev Naprave

1. **Registrirajte Napravo v Nadzorni Plošči**
   - Kliknite "Dodaj Napravo" v nadzorni plošči
   - Vnesite MAC naslov vašega ESP32
   - Shranite generirane MQTT poverilnice

2. **Konfigurirajte ESP32**
   - Odprite `arduino/arduino_mqtt_provisioning/arduino_mqtt_provisioning.ino`
   - Posodobite WiFi poverilnice:
     ```cpp
     const char* ssid = "VAŠE_WIFI_IME";
     const char* wifi_password = "VAŠE_WIFI_GESLO";
     ```
   - Posodobite MQTT nastavitve:
     ```cpp
     const char* mqtt_server = "IP_VAŠEGA_STREŽNIKA";
     const char* mqtt_user = "MQTT_UPORABNIK_NAPRAVE";
     const char* mqtt_pass = "MQTT_GESLO_NAPRAVE";
     ```
   - Posodobite URL backenda (Caddy reverse proxy):
     ```cpp
     const char* backend_url = "http://IP_VAŠEGA_STREŽNIKA";
     ```

3. **Dodajte MQTT Poverilnice v Posrednika**
   ```bash
   # Pridobite ime MQTT kontejnerja
   docker ps | grep mosquitto
   
   # Dodajte poverilnice naprave
   docker exec -it <ime_kontejnerja> mosquitto_passwd -b /mosquitto/config/passwords.txt <mqtt_uporabnik> <mqtt_geslo>
   
   # Ponovno naložite Mosquitto
   docker exec -it <ime_kontejnerja> kill -HUP 1
   ```

4. **Naložite na ESP32**
   - Namestite zahtevane knjižnice v Arduino IDE:
     - WiFi (vgrajeno)
     - PubSubClient
     - ArduinoJson
     - HTTPClient (vgrajeno)
     - WiFiClientSecure (vgrajeno)
     - Update (vgrajeno)
   - Izberite ESP32 ploščo
   - Naložite skico

5. **(Opcijsko) Namestite Android Aplikacijo**
   - Odprite `android/` mapo v Android Studio
   - Sinhronizirajte Gradle
   - Zgradite in zaženite na napravi/emulatorju
   - Konfigurirajte URL strežnika ob prvem zagonu

## API Dokumentacija

### Avtentikacijske Končne Točke

- `POST /api/auth/register` - Registracija uporabnika
- `POST /api/auth/login` - Prijava uporabnika

### Končne Točke za Naprave

- `POST /api/devices` - Registracija nove naprave
- `GET /api/devices` - Pridobi vse naprave
- `GET /api/devices/{id}` - Pridobi podrobnosti naprave
- `DELETE /api/devices/{id}` - Izbriši napravo
- `GET /api/devices/{id}/telemetry` - Pridobi telemetrijo naprave

### Končne Točke za Vdelano Programsko Opremo

- `POST /api/firmware/upload` - Naloži vdelano programsko opremo (.bin)
- `GET /api/firmware` - Pridobi vse verzije
- `GET /api/firmware/{id}/download` - Prenesi vdelano programsko opremo
- `DELETE /api/firmware/{id}` - Izbriši vdelano programsko opremo
- `PATCH /api/firmware/{id}/set-latest` - Označi kot najnovejšo

### OTA Končne Točke (specifične za napravo)

- `POST /api/devices/{id}/ota/start` - Sproži OTA (opcijsko `firmware_id`)
- `POST /api/devices/{id}/ota/stop` - Prekliči OTA

## MQTT Teme

Teme naprav uporabljajo MAC naslov kot identifikator:

- `devices/{MAC}/telemetry` - Naprava pošilja telemetrijske podatke
  ```json
  {
    "voltage": 230.5,
    "current": 2.3,
    "power": 529.15,
    "timestamp": 123456
  }
  ```

- `devices/{MAC}/status` - Posodobitve statusa naprave
  ```json
  {
    "status": "online",
    "private_ip": "192.168.1.100",
    "public_ip": "203.0.113.10",
    "rssi": -45,
    "ota": "idle"
  }
  ```

- `devices/{MAC}/info` - Informacije o napravi
  ```json
  {
    "firmware": "1.0.0",
    "mac": "AABBCCDDEEFF",
    "private_ip": "192.168.1.100"
  }
  ```

- `devices/{MAC}/ota` - OTA ukaz (JSON)
  ```json
  {
    "command": "start",
    "firmware_url": "http://IP_STREŽNIKA/api/firmware/123/download"
  }
  ```

## Okoljske Spremenljivke

### Backend
- `DATABASE_URL` - PostgreSQL povezava
- `SECRET_KEY` - JWT podpisni ključ
- `MQTT_BROKER` - Ime gostitelja MQTT posrednika
- `MQTT_PORT` - Port MQTT posrednika
- `MQTT_ADMIN_USER` - Skrbniško MQTT uporabniško ime
- `MQTT_ADMIN_PASS` - Skrbniško MQTT geslo
- `MQTT_BROKER_HOST` - Javni IP/hostname za naprave
- `FIRMWARE_STORAGE_DIR` - Mapa za shranjevanje .bin datotek

### Frontend
- `VITE_API_BASE` - URL backend API-ja (privzeto uporablja trenutno domeno)

### Android App
- Konfigurirano v aplikaciji prek Settings zaslona
- Shranjeno v šifrirani SharedPreferences

## Varnostna Opozorila

⚠️ **Produkcijska Namestitev:**
1. Spremenite `SECRET_KEY` v docker-compose.yml
2. Spremenite MQTT skrbniške poverilnice
3. Uporabite močna PostgreSQL gesla
4. Omogočite HTTPS/TLS za splet in MQTT (opcijsko)
5. Uporabite ustrezna požarna pravila
6. Redne varnostne posodobitve

## Odpravljanje Težav

### Naprava se ne Povezuje z MQTT
1. Preverite, ali so MQTT poverilnice dodane v Mosquitto
2. Preverite, ali lahko naprava doseže IP MQTT posrednika
3. Preverite dnevnike MQTT posrednika: `docker logs <mqtt_kontejner>`
4. Zagotovite, da požarni zid dovoljuje port 1883

### Brez Telemetrijskih Podatkov
1. Preverite, ali je naprava registrirana v podatkovni bazi
2. Preverite, ali deluje MQTT naročnik: `docker ps`
3. Preglejte dnevnike naročnika: `docker logs <mqtt_subscriber_kontejner>`
4. Testirajte MQTT povezavo z mosquitto_sub

### OTA Posodobitev ne Uspe
1. Zagotovite, da je datoteka vdelane programske opreme pravilno naložena
2. Preverite, ali ima ESP32 dovolj prostega flash prostora
3. Preverite, ali je URL backenda dostopen iz naprave
4. Preverite serijski izhod ESP32 za sporočila o napakah

### Nadzorna Plošča se ne Naloži
1. Preverite, ali vsi kontejnerji delujejo: `docker ps`
2. Preverite dostopnost backenda: `curl http://localhost/api/health`
3. Preverite dnevnike frontend kontejnerja: `docker logs <frontend_kontejner>`

## Razvoj

### Lokalni Zagon

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**MQTT Naročnik:**
```bash
cd backend
python -m app.mqtt_subscriber
```

**Android Aplikacija:**
```bash
cd android
# Odprite v Android Studio
# Zgradite in zaženite
```

## URL-ji Sistema

- **Nadzorna Plošča**: http://localhost
- **API Dokumentacija**: http://localhost/docs
- **Backend Health**: http://localhost/api/health
- **PostgreSQL**: localhost:5432
- **MQTT Posrednik**: localhost:1883

## Privzete Poverilnice

**MQTT Skrbnik** (za backend naročnika):
- Uporabniško ime: `admin`
- Geslo: `admin123`

⚠️ Spremenite te v produkciji!

## Podpora

Preverite:
1. [Polna Dokumentacija](README.md)
2. [Hiter Začetek](QUICKSTART.md)
3. Dnevniki kontejnerjev: `docker-compose logs -f`
4. API dokumentacija: http://localhost/docs

---

**Srečno z vašim projektom! 🎉**
