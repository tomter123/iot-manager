@echo off
REM MQTT Credentials Management Script for Windows
REM Helper script to add device credentials to Mosquitto

setlocal enabledelayedexpansion

echo === MQTT Credentials Manager ===
echo.

REM Find Mosquitto container
for /f "tokens=*" %%i in ('docker ps --filter "ancestor=eclipse-mosquitto:2.0" --format "{{.Names}}"') do set CONTAINER=%%i

if "!CONTAINER!"=="" (
    echo Error: Mosquitto container not found!
    echo Please ensure the Mosquitto container is running:
    echo   docker-compose up -d mqtt
    pause
    exit /b 1
)

echo Found Mosquitto container: !CONTAINER!
echo.

if "%1"=="add" (
    if "%2"=="" (
        echo Usage: %0 add username password
        pause
        exit /b 1
    )
    if "%3"=="" (
        echo Usage: %0 add username password
        pause
        exit /b 1
    )
    goto :add_credential
) else if "%1"=="sync" (
    goto :sync_devices
) else if "%1"=="list" (
    goto :list_users
) else if "%1"=="reload" (
    goto :reload_mosquitto
) else (
    goto :interactive
)

:interactive
echo Select an option:
echo   1) Add single device credentials
echo   2) Sync all devices from database
echo   3) List all MQTT users
echo   4) Reload Mosquitto
echo   5) Exit
echo.
set /p choice="Choice [1-5]: "

if "%choice%"=="1" goto :prompt_credentials
if "%choice%"=="2" goto :sync_devices
if "%choice%"=="3" goto :list_users
if "%choice%"=="4" goto :reload_mosquitto
if "%choice%"=="5" goto :exit
echo Invalid choice
pause
exit /b 1

:prompt_credentials
set /p username="Enter MQTT username: "
set /p password="Enter MQTT password: "
set "2=!username!"
set "3=!password!"
goto :add_credential

:add_credential
echo Adding credentials for user: %2
docker exec -it !CONTAINER! mosquitto_passwd -b /mosquitto/config/passwords.txt %2 %3
if errorlevel 1 (
    echo Failed to add credentials
    pause
    exit /b 1
)
echo Credentials added successfully
goto :reload_mosquitto

:sync_devices
echo Syncing all devices from database...
echo.

REM Find backend container
for /f "tokens=*" %%i in ('docker ps --filter "name=backend" --format "{{.Names}}"') do (
    echo %%i | find /i "subscriber" >nul
    if errorlevel 1 set BACKEND_CONTAINER=%%i
)

if "!BACKEND_CONTAINER!"=="" (
    echo Error: Backend container not found!
    pause
    exit /b 1
)

docker exec -it !BACKEND_CONTAINER! python /app/sync_mqtt_credentials.py
goto :end

:list_users
echo Current MQTT users:
echo.
docker exec -it !CONTAINER! cmd /c "type C:\mosquitto\config\passwords.txt"
goto :end

:reload_mosquitto
echo Reloading Mosquitto configuration...
docker exec -it !CONTAINER! kill -HUP 1
if errorlevel 1 (
    echo Failed to reload Mosquitto
    pause
    exit /b 1
)
echo Mosquitto reloaded successfully
goto :end

:end
echo.
echo Done!
pause
exit /b 0

:exit
echo Exiting...
exit /b 0
