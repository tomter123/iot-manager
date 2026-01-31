# Projekt MQTT OTA — Dokumentacija (slovensko)

Ta projekt je preprost skeleton sistema za upravljanje OTA (over-the-air) nad napravami preko MQTT, z ločenim frontend-om in backend-om v Docker kontejnerjih.

Arhitektura:
- Backend: `backend` — FastAPI aplikacija, REST API za avtentikacijo in osnovne operacije. Uporablja PostgreSQL v produkciji (konfigurirano preko `DATABASE_URL`) in lahko defaultno pade na SQLite pri lokalnem razvoju.
- Frontend: `frontend` — React aplikacija (Vite). Komunikacija z backend-om poteka prek naslovov `/api/...` (v docker-compose so izpostavljeni ustrezni porti).
- MQTT broker: `mqtt` — Eclipse Mosquitto (docker service). Naprave (Arduino, Android) se povezujejo nanj.

Kako zagnati (zahteva Docker & Docker Compose):

```bash
docker compose up --build
```

Po zagonu:
- Backend API bo na `http://localhost` (npr. `http://localhost/api/health`).
- Frontend bo na `http://localhost`.
- MQTT broker na `localhost:1883`.

Avtentikacija:
- Endpoints: `POST /api/auth/register` in `POST /api/auth/login`.
- Gesla se hasha s `bcrypt` (passlib). Po uspešnem loginu backend vrne JWT token (preprost jose token). Frontend trenutno shranjuje token v pomnilnik (za produkcijo implementirajte varnejše shranjevanje).

Klientske aplikacije:
- Arduino: `arduino/arduino_mqtt_provisioning/arduino_mqtt_provisioning.ino` — primer povezave do WiFi in Mosquitto brokera, ter objava heartbeat teme.
- Android: `android` — minimalen skeleton. Odprite v Android Studio za nadaljnji razvoj.

Naslednji koraki (predlagano):
- Dodati robustno avtentikacijo z osveževanjem tokenov (refresh tokens).
- Implementirati upravljanje naprav, verzioniranje firmware in endpoint za sprožitev OTA (backend bo objavljal MQTT sporočilo napravam z URL-jem za firmware).
- V frontend dodati register, reset gesla, upravljanje naprav in loge.

Če želite, lahko nadaljujem z implementacijo OTA endpointov in upravljanjem naprav.
