# MQTT OTA Manager - Android App

Native Android application for managing MQTT OTA devices with configurable server IP.

## Features

- ✅ **Server Configuration** - Save and configure backend server IP address
- ✅ **User Authentication** - Secure login with encrypted credentials storage
- ✅ **Device Management** - View all approved devices with real-time status
- ✅ **Device Details** - Comprehensive view of device information (MAC, IPs, firmware, MQTT credentials)
- ✅ **Admin Provisioning** - Approve/reject pending devices (admin only)
- ✅ **Pull to Refresh** - Swipe down to refresh device lists
- ✅ **Logout** - Secure session management

## Requirements

- **Android Studio**: Arctic Fox (2020.3.1) or newer
- **Minimum Android SDK**: 24 (Android 7.0 Nougat)
- **Target Android SDK**: 34 (Android 14)
- **JDK**: 17 or newer
- **Kotlin**: 1.9.0

## Setup & Installation

### 1. Open Project in Android Studio

```bash
cd android
# Open this directory in Android Studio
```

### 2. Sync Gradle

Android Studio will automatically sync Gradle dependencies. If not:
- Click **File → Sync Project with Gradle Files**

### 3. Configure Server URL (First Launch)

On first launch:
1. Click **Server Settings** button on login screen
2. Enter your backend server URL (e.g., `http://192.168.1.198:8000`)
3. Click **Save**
4. Return to login screen

**Default Server URL**: `http://192.168.1.198:8000`

### 4. Build & Run

- Connect an Android device via USB or start an emulator
- Click **Run** (green play button) in Android Studio

## Usage

### Login
- **Username**: `admin`
- **Password**: `admin`

### View Devices
- After login, you'll see the **Devices** tab
- Pull down to refresh the list
- Tap any device to view details

### Approve Devices (Admin Only)
- Switch to **Provisioning** tab (bottom navigation)
- View pending devices
- Tap **Approve** or **Reject**

### Change Server URL
- Tap **⋮** menu → **Settings**
- Modify server URL
- Click **Save**

### Logout
- Tap **⋮** menu → **Logout**

