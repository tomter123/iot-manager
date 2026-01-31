#!/bin/bash

# MQTT Credentials Management Script
# Helper script to add device credentials to Mosquitto

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== MQTT Credentials Manager ===${NC}\n"

# Find Mosquitto container
CONTAINER=$(docker ps --filter "ancestor=eclipse-mosquitto:2.0" --format "{{.Names}}" 2>/dev/null | head -n 1)

if [ -z "$CONTAINER" ]; then
    echo -e "${RED}Error: Mosquitto container not found!${NC}"
    echo "Please ensure the Mosquitto container is running:"
    echo "  docker-compose up -d mqtt"
    exit 1
fi

echo -e "Found Mosquitto container: ${GREEN}$CONTAINER${NC}\n"

# Function to add a single credential
add_credential() {
    local username=$1
    local password=$2
    
    echo -e "Adding credentials for user: ${YELLOW}$username${NC}"
    
    if docker exec -it "$CONTAINER" mosquitto_passwd -b /mosquitto/config/passwords.txt "$username" "$password"; then
        echo -e "${GREEN}✓ Credentials added successfully${NC}"
        return 0
    else
        echo -e "${RED}✗ Failed to add credentials${NC}"
        return 1
    fi
}

# Function to reload Mosquitto
reload_mosquitto() {
    echo -e "\n${YELLOW}Reloading Mosquitto configuration...${NC}"
    if docker exec -it "$CONTAINER" kill -HUP 1; then
        echo -e "${GREEN}✓ Mosquitto reloaded${NC}"
    else
        echo -e "${RED}✗ Failed to reload Mosquitto${NC}"
    fi
}

# Function to sync all devices from database
sync_all_devices() {
    echo -e "${YELLOW}Syncing all devices from database...${NC}\n"
    
    # Run the Python sync script in the backend container
    BACKEND_CONTAINER=$(docker ps --filter "name=backend" --format "{{.Names}}" | grep -v subscriber | head -n 1)
    
    if [ -z "$BACKEND_CONTAINER" ]; then
        echo -e "${RED}Error: Backend container not found!${NC}"
        exit 1
    fi
    
    docker exec -it "$BACKEND_CONTAINER" python /app/sync_mqtt_credentials.py
}

# Function to list all users
list_users() {
    echo -e "${YELLOW}Current MQTT users:${NC}\n"
    docker exec -it "$CONTAINER" cat /mosquitto/config/passwords.txt | cut -d':' -f1
}

# Main menu
if [ "$1" == "add" ]; then
    # Add single credential
    if [ -z "$2" ] || [ -z "$3" ]; then
        echo "Usage: $0 add <username> <password>"
        exit 1
    fi
    add_credential "$2" "$3"
    reload_mosquitto
    
elif [ "$1" == "sync" ]; then
    # Sync all devices from database
    sync_all_devices
    
elif [ "$1" == "list" ]; then
    # List all users
    list_users
    
elif [ "$1" == "reload" ]; then
    # Just reload Mosquitto
    reload_mosquitto
    
else
    # Interactive mode
    echo "Select an option:"
    echo "  1) Add single device credentials"
    echo "  2) Sync all devices from database"
    echo "  3) List all MQTT users"
    echo "  4) Reload Mosquitto"
    echo "  5) Exit"
    echo ""
    read -p "Choice [1-5]: " choice
    
    case $choice in
        1)
            read -p "Enter MQTT username: " username
            read -sp "Enter MQTT password: " password
            echo ""
            add_credential "$username" "$password"
            reload_mosquitto
            ;;
        2)
            sync_all_devices
            ;;
        3)
            list_users
            ;;
        4)
            reload_mosquitto
            ;;
        5)
            echo "Exiting..."
            exit 0
            ;;
        *)
            echo -e "${RED}Invalid choice${NC}"
            exit 1
            ;;
    esac
fi

echo -e "\n${GREEN}Done!${NC}"
