# Kontrolni Seznam za Namestitev - MQTT OTA Projekt

Uporabite ta kontrolni seznam za zagotovitev varnega in zanesljivega nameščanja v produkciji ali testnem okolju.

## 🔐 Varnost

### Sprememba Privzetih Gesel

- [ ] **PostgreSQL Geslo**
  - Lokacija: `docker-compose.yml`
  - Spremenite `POSTGRES_PASSWORD` in `DATABASE_URL`
  - Uporabite močno geslo (vsaj 16 znakov)

- [ ] **MQTT Skrbniške Poverilnice**
  - Lokacija: `docker-compose.yml`
  - Spremenite `MQTT_ADMIN_USER` in `MQTT_ADMIN_PASS`
  - Posodobite `mosquitto/passwords.txt`
  ```bash
  docker exec -it <mqtt_kontejner> mosquitto_passwd -c /mosquitto/config/passwords.txt nov_skrbnik
  docker exec -it <mqtt_kontejner> kill -HUP 1
  ```

- [ ] **Backend SECRET_KEY**
  - Lokacija: `docker-compose.yml`
  - Generirajte nov varnostni ključ:
  ```python
  import secrets
  print(secrets.token_urlsafe(32))
  ```
  - Zamenjajte v `SECRET_KEY` okoljski spremenljivki

- [ ] **MQTT Poverilnice Naprav**
  - Generirajte unikatne, močne poverilnice za vsako napravo
  - Shranjujte varno (npr. upravljalnik gesel)
  - Ne uporabljajte istih poverilnic za več naprav

### Omrežna Varnost

- [ ] **Požarni Zid**
  - Dovolite samo potrebne porte:
    - 80 (HTTP - Caddy)
    - 1883 (MQTT - samo iz omrežja naprav)
    - 5432 (PostgreSQL - samo interno)
  - Blokirajte vse druge vhodne povezave

- [ ] **Omrežna Izolacija**
  - Razmislite o uporabi Docker omrežij za izolacijo
  - MQTT na ločenem omrežju za IoT naprave
  - Baza podatkov nedostopna iz zunaj

- [ ] **HTTPS/TLS (Opcijsko)**
  - Namestite SSL certifikat (Let's Encrypt)
  - Konfigurirajte Caddy za HTTPS
  - Preusmerite HTTP na HTTPS
  - Posodobite `backend_url` v ESP32 na `https://`

- [ ] **MQTT TLS (Opcijsko)**
  - Generirajte certifikate za Mosquitto
  - Konfigurirajte port 8883 (MQTTS)
  - Posodobite ESP32 za uporabo SSL
  - Dodajte CA certifikat v ESP32 kodo

## 🐳 Docker Namestitev

### Osnovna Konfiguracija

- [ ] **Docker Compose**
  - Preverite verzijo: `docker-compose --version`
  - Priporočeno: 2.x ali novejši

- [ ] **Docker Volume Backups**
  - Backup `postgres_data` volume
  - Backup `firmware_storage` volume
  - Nastavite cron za avtomatske backupe
  ```bash
  # Primer backup skripta
  docker run --rm -v projekt_mqtt_ota_postgres_data:/data -v $(pwd)/backup:/backup alpine tar czf /backup/db_backup_$(date +%Y%m%d).tar.gz /data
  ```

- [ ] **Omrežna Konfiguracija**
  - Preverite, ali so vsi kontejnerji v istem Docker omrežju
  - Testirajte povezljivost med storitvami

### Mejne Vrednosti Virov

- [ ] **PostgreSQL**
  ```yaml
  deploy:
    resources:
      limits:
        memory: 512M
      reservations:
        memory: 256M
  ```

- [ ] **Backend & Subscriber**
  ```yaml
  deploy:
    resources:
      limits:
        memory: 256M
      reservations:
        memory: 128M
  ```

### Logging

- [ ] **Konfigurirajte Log Rotation**
  ```yaml
  logging:
    driver: "json-file"
    options:
      max-size: "10m"
      max-file: "3"
  ```

## 📱 ESP32 Konfiguracija

### Povezljivost

- [ ] **WiFi Nastavitve**
  - Konfigurirajte SSID in geslo
  - Preverite moč signala (RSSI > -70 dBm)
  - Uporabite 2.4GHz WiFi (ESP32 ne podpira 5GHz)

- [ ] **Strežniški URL-ji**
  - `mqtt_server`: Javno dostopen IP/hostname
  - `backend_url`: Javno dostopen URL (brez porta za Caddy)
  - Testirajte dostopnost iz ESP32 omrežja

- [ ] **MQTT Poverilnice**
  - Uporabite poverilnice generirane v nadzorni plošči
  - Preverite, ali so dodane v Mosquitto
  - Testirajte povezavo z MQTT Explorer

### OTA Pripravljenost

- [ ] **Flash Prostor**
  - Zagotovite vsaj 1.5MB prostega flash
  - Uporabite ustrezno particijsko shemo
  - Arduino IDE: Tools > Partition Scheme > Default 4MB with spiffs

- [ ] **Verzioniranje**
  - Nastavite `firmware_version` v skici
  - Uporabite semantično verzioniranje (npr. 1.0.0)
  - Povečajte verzijo pri vsaki posodobitvi

- [ ] **Timeout Nastavitve**
  ```cpp
  const int ota_window_duration = 300000; // 5 minut
  const int ota_timeout = 60000;          // 60 sekund za prenos
  ```

### Hardverska Konfiguracija

- [ ] **Senzorji Moči**
  - Napetostni delilnik kalibriran
  - Tokovni senzor (npr. ACS712) priključen
  - ADC kalibracija izvedena

- [ ] **Napajanje**
  - Stabilno 5V napajanje
  - Ustrezen amperaža (vsaj 1A)
  - Bypass kondenzatorji nameščeni

## 🌐 Spletna Nadzorna Plošča

### Backend

- [ ] **Okoljske Spremenljivke**
  - `DATABASE_URL` - pravilna
  - `SECRET_KEY` - spremenjena
  - `MQTT_BROKER` - nastavljeno na `mqtt`
  - `MQTT_BROKER_HOST` - javni IP za naprave
  - `FIRMWARE_STORAGE_DIR` - nastavljeno na `/app/firmware_storage`

- [ ] **Migracije Baze**
  ```bash
  docker exec -it <backend_kontejner> python migrate_db.py
  ```

- [ ] **Skrbniški Račun**
  ```bash
  docker exec -it <backend_kontejner> python init_admin.py
  ```

### Frontend

- [ ] **API URL**
  - Nastavi `VITE_API_BASE` v docker-compose.yml
  - Testiranje iz brskalnika
  - CORS konfiguracija pravilna v backend

- [ ] **Preverjanje Dostopa**
  - http://localhost - Nadzorna plošča
  - http://localhost/docs - API dokumentacija
  - http://localhost/api/health - Health check

## 📲 Android Aplikacija

### Build Konfiguracija

- [ ] **SDK Verzije**
  - `compileSdk 34`
  - `targetSdk 34`
  - `minSdk 24`
  - Posodobite, če je potrebno

- [ ] **Podpisovanje Aplikacije**
  - Generirajte release keystore
  - Konfigurirajte v `build.gradle`
  - Hranite keystore varno

### Povezljivost

- [ ] **Server URL**
  - Konfigurirajte v aplikaciji ob prvem zagonu
  - Uporabite javno dostopen URL
  - Brez porta (Caddy proxy)

- [ ] **Dovoljenja**
  - INTERNET - omogočeno v manifest
  - Network Security Config (če HTTP)

## 🧪 Testiranje

### Osnovni Funkcionalnost

- [ ] **Registracija Uporabnika**
  - Ustvarite testnega uporabnika
  - Preverite JWT token delovanje
  - Testirajte odjavo/prijavo

- [ ] **Registracija Naprave**
  - Registrirajte testno napravo
  - Preverite MQTT poverilnice
  - Preverite zapis v bazi

- [ ] **MQTT Povezava**
  - ESP32 se poveže z MQTT
  - Status se posodobi na "online"
  - Preveri serijski izhod

- [ ] **Telemetrija**
  - ESP32 pošilja telemetrijo
  - Podatki se shranijo v bazo
  - Prikaz v nadzorni plošči
  - Preverite časovne žige

### OTA Testiranje

- [ ] **Nalaganje Vdelane Programske Opreme**
  - Izvozite .bin iz Arduino IDE
  - Naložite preko nadzorne plošče
  - Preverite, ali je shranjena v `/app/firmware_storage`

- [ ] **Sprožitev OTA**
  - Kliknite "Start OTA Window" za napravo
  - Preverite MQTT sporočilo:
    ```bash
    docker exec -it <mqtt_kontejner> mosquitto_sub -h localhost -t "devices/#" -u admin -P admin123
    ```

- [ ] **ESP32 OTA Proces**
  - ESP32 prejme OTA ukaz
  - Prenese vdelano programsko opremo
  - Namesti posodobitev
  - Se ponovno zažene
  - Prijavi novo verzijo

- [ ] **Preklicevanje OTA**
  - Kliknite "Stop OTA Window"
  - ESP32 zavrne OTA ukaze
  - Status se vrne v "idle"

### Obremenitveno Testiranje

- [ ] **Večkratne Naprave**
  - Povežite vsaj 3 naprave hkrati
  - Preverite telemetrijo od vseh
  - Sprožite OTA za več naprav

- [ ] **Velike .bin Datoteke**
  - Testirajte z >1MB vdelano programsko opremo
  - Preverite časovne limite prenosa
  - Spremljajte porabljen prostor

## 📊 Spremljanje

### Dnevniki

- [ ] **Backend Dnevniki**
  ```bash
  docker logs projekt_mqtt_ota-backend-1 --tail 100 -f
  ```

- [ ] **MQTT Dnevniki**
  ```bash
  docker logs projekt_mqtt_ota-mqtt-1 --tail 100 -f
  ```

- [ ] **Subscriber Dnevniki**
  ```bash
  docker logs projekt_mqtt_ota-mqtt-subscriber-1 --tail 100 -f
  ```

### Health Checks

- [ ] **Backend Health**
  ```bash
  curl http://localhost/api/health
  ```

- [ ] **PostgreSQL**
  ```bash
  docker exec -it <postgres_kontejner> psql -U postgres -c "SELECT version();"
  ```

- [ ] **MQTT**
  ```bash
  docker exec -it <mqtt_kontejner> mosquitto_sub -h localhost -t "\$SYS/#" -C 1
  ```

### Metrike

- [ ] **Uporaba Diska**
  ```bash
  docker system df
  docker volume ls
  ```

- [ ] **Uporaba Spomina**
  ```bash
  docker stats --no-stream
  ```

- [ ] **Omrežni Promet**
  ```bash
  docker stats --format "table {{.Container}}\t{{.NetIO}}"
  ```

## 🔄 Backup in Obnovitev

### Backup Postopek

- [ ] **Backup Baze Podatkov**
  ```bash
  docker exec <postgres_kontejner> pg_dump -U postgres postgres > backup_$(date +%Y%m%d).sql
  ```

- [ ] **Backup Vdelane Programske Opreme**
  ```bash
  docker run --rm -v projekt_mqtt_ota_firmware_storage:/data -v $(pwd):/backup alpine tar czf /backup/firmware_$(date +%Y%m%d).tar.gz /data
  ```

- [ ] **Backup Konfiguracije**
  ```bash
  tar czf config_backup_$(date +%Y%m%d).tar.gz docker-compose.yml Caddyfile mosquitto/
  ```

### Obnovitev

- [ ] **Dokumentirajte Obnovitveni Postopek**
  - Zapišite korake za obnovitev baze
  - Testirajte obnovitev na testnem okolju
  - Dokumentirajte potreben čas

- [ ] **Disaster Recovery Plan**
  - Definirajte RTO (Recovery Time Objective)
  - Definirajte RPO (Recovery Point Objective)
  - Identificirajte kritične storitve

## 📝 Dokumentacija

### Posodobitve

- [ ] **README**
  - Posodobite IP naslove/URL-je
  - Dokumentirajte spremembe konfiguracije
  - Dodajte znane težave

- [ ] **Aplikacijska Shema**
  - Dokumentirajte API sprembe
  - Posodobite MQTT sheme tem
  - Verzija JSON payload struktur

### Uporabniški Priročnik

- [ ] **Navodila za Registracijo Naprav**
- [ ] **Vodnik za OTA Posodobitve**
- [ ] **Navodila za Odpravljanje Težav**
- [ ] **API Uporabniška Dokumentacija**

## ✅ Končna Kontrola

Pred sprostitev v produkcijo:

- [ ] Vsa gesla spremenjena
- [ ] Požarni zid konfiguriran
- [ ] Backupi avtomatizirani
- [ ] Spremljanje nastavljeno
- [ ] Dokumentacija posodobljena
- [ ] Vse teste prestali
- [ ] Disaster recovery plan pripravljen
- [ ] Tim seznanjen s postopki

## 🚀 Po Namestitvi

### Tedensko

- [ ] Preverite dnevnike za napake
- [ ] Preverite uporabo diska
- [ ] Preverite OTA uspešnost

### Mesečno

- [ ] Testirajte postopke obnovitve
- [ ] Preverite varnostne posodobitve
- [ ] Preglejte metrike delovanja

### Četrtletno

- [ ] Revizija varnosti
- [ ] Posodobite Docker slike
- [ ] Preglejte disaster recovery plan

---

**Uspešno Namestitev! 🎉**
