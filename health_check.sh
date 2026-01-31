#!/bin/bash

# System Health Check Script for EMS
# Verifies all components are running correctly

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo ""
echo "===================================="
echo "   EMS System Health Check"
echo "===================================="
echo ""

# Check Docker is running
echo "[1/6] Checking Docker..."
if ! docker version > /dev/null 2>&1; then
    echo -e "${RED}[FAIL]${NC} Docker is not running or not installed"
    echo "Please start Docker and try again"
    exit 1
fi
echo -e "${GREEN}[OK]${NC} Docker is running"
echo ""

# Check containers
echo "[2/6] Checking containers..."
if ! docker-compose ps | grep -q "Up"; then
    echo -e "${RED}[FAIL]${NC} Containers are not running"
    echo "Run: docker-compose up -d"
    exit 1
fi
echo -e "${GREEN}[OK]${NC} Containers are running"
echo ""

# Check backend
echo "[3/6] Checking backend API..."
if curl -s http://localhost:8000/api/health > /dev/null 2>&1; then
    echo -e "${GREEN}[OK]${NC} Backend API responding"
else
    echo -e "${YELLOW}[WARN]${NC} Backend API not responding"
    echo "This may take a moment to start up"
fi
echo ""

# Check frontend
echo "[4/6] Checking frontend..."
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${GREEN}[OK]${NC} Frontend responding"
else
    echo -e "${YELLOW}[WARN]${NC} Frontend not responding"
    echo "This may take a moment to start up"
fi
echo ""

# Check MQTT
echo "[5/6] Checking MQTT broker..."
MQTT_CONTAINER=$(docker ps --filter "ancestor=eclipse-mosquitto:2.0" --format "{{.Names}}" | head -n 1)
if [ -z "$MQTT_CONTAINER" ]; then
    echo -e "${RED}[FAIL]${NC} MQTT container not found"
else
    echo -e "${GREEN}[OK]${NC} MQTT broker running: $MQTT_CONTAINER"
fi
echo ""

# Show container status
echo "[6/6] Container status:"
docker-compose ps
echo ""

# Summary
echo "===================================="
echo "      System Status Summary"
echo "===================================="
echo ""
echo "Dashboard:  http://localhost:3000"
echo "API Docs:   http://localhost:8000/docs"
echo "Backend:    http://localhost:8000"
echo "MQTT:       localhost:1883"
echo "Database:   localhost:5432"
echo ""
echo "===================================="
echo ""

# Next steps
echo "Next steps:"
echo "1. Open http://localhost:3000 in your browser"
echo "2. Register a new user account"
echo "3. Login to the dashboard"
echo "4. Add your first ESP32 device"
echo ""
echo "For detailed instructions, see QUICKSTART.md"
echo ""
