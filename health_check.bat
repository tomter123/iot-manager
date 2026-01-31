@echo off
REM System Health Check Script for EMS
REM Verifies all components are running correctly

echo.
echo ====================================
echo    EMS System Health Check
echo ====================================
echo.

REM Check Docker is running
echo [1/6] Checking Docker...
docker version >nul 2>&1
if errorlevel 1 (
    echo [FAIL] Docker is not running or not installed
    echo Please start Docker Desktop and try again
    pause
    exit /b 1
)
echo [OK] Docker is running
echo.

REM Check containers
echo [2/6] Checking containers...
docker-compose ps | find "Up" >nul
if errorlevel 1 (
    echo [FAIL] Containers are not running
    echo Run: docker-compose up -d
    pause
    exit /b 1
)
echo [OK] Containers are running
echo.

REM Check backend
echo [3/6] Checking backend API...
curl -s http://localhost:8000/api/health >nul 2>&1
if errorlevel 1 (
    echo [WARN] Backend API not responding
    echo This may take a moment to start up
) else (
    echo [OK] Backend API responding
)
echo.

REM Check frontend
echo [4/6] Checking frontend...
curl -s http://localhost:3000 >nul 2>&1
if errorlevel 1 (
    echo [WARN] Frontend not responding
    echo This may take a moment to start up
) else (
    echo [OK] Frontend responding
)
echo.

REM Check MQTT
echo [5/6] Checking MQTT broker...
for /f "tokens=*" %%i in ('docker ps --filter "ancestor=eclipse-mosquitto:2.0" --format "{{.Names}}"') do set MQTT_CONTAINER=%%i
if "!MQTT_CONTAINER!"=="" (
    echo [FAIL] MQTT container not found
) else (
    echo [OK] MQTT broker running: !MQTT_CONTAINER!
)
echo.

REM Show container status
echo [6/6] Container status:
docker-compose ps
echo.

REM Summary
echo ====================================
echo       System Status Summary
echo ====================================
echo.
echo Dashboard:  http://localhost:3000
echo API Docs:   http://localhost:8000/docs
echo Backend:    http://localhost:8000
echo MQTT:       localhost:1883
echo Database:   localhost:5432
echo.
echo ====================================
echo.

REM Next steps
echo Next steps:
echo 1. Open http://localhost:3000 in your browser
echo 2. Register a new user account
echo 3. Login to the dashboard
echo 4. Add your first ESP32 device
echo.
echo For detailed instructions, see QUICKSTART.md
echo.

pause
