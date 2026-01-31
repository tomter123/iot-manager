import React, {useState, useEffect} from 'react'
import './App.css'

const API_BASE = import.meta.env.VITE_API_BASE || `${window.location.protocol}//${window.location.host}`

export default function App(){
  const [loginUsername, setLoginUsername] = useState('')
  const [loginPassword, setLoginPassword] = useState('')
  const [registerUsername, setRegisterUsername] = useState('')
  const [registerPassword, setRegisterPassword] = useState('')
  const [loginError, setLoginError] = useState('')
  const [token, setToken] = useState(null)
  const [isAdmin, setIsAdmin] = useState(false)
  const [username, setUsername] = useState('')
  const [view, setView] = useState('devices') // 'devices', 'users'

  useEffect(()=>{
    const t = localStorage.getItem('access_token')
    const admin = localStorage.getItem('is_admin')
    const storedUsername = localStorage.getItem('username')
    if(t) {
      setToken(t)
      setIsAdmin(admin === 'true')
      setUsername(storedUsername || '')
    }
  }, [])

  async function login(e){
    e.preventDefault()
    setLoginError('')
    const res = await fetch(`${API_BASE}/api/auth/login`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({username: loginUsername, password: loginPassword})
    })
    if(res.ok){
      const data = await res.json()
      setToken(data.access_token)
      setIsAdmin(data.is_admin || false)
      setUsername(data.username || '')
      localStorage.setItem('access_token', data.access_token)
      localStorage.setItem('is_admin', data.is_admin ? 'true' : 'false')
      localStorage.setItem('username', data.username || '')
      setLoginError('')
    }else{
      setLoginError('Invalid username or password')
    }
  }

  async function register(e){
    e.preventDefault()
    const res = await fetch(`${API_BASE}/api/auth/register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({username: registerUsername, password: registerPassword})
    })
    if(res.ok){
      alert('User registered successfully')
      setRegisterUsername('')
      setRegisterPassword('')
    } else {
      const err = await res.json().catch(()=>({detail:'error'}))
      alert('Register failed: ' + (err.detail || 'error'))
    }
  }

  function logout(){
    setToken(null)
    setIsAdmin(false)
    setUsername('')
    localStorage.removeItem('access_token')
    localStorage.removeItem('is_admin')
    localStorage.removeItem('username')
  }

  if (!token) {
    return (
      <div className="login-container">
        <div className="login-box">
          <h1>EMS - Energy Management System</h1>
          <div className="login-forms">
            <div className="form-section">
              <h3>Login</h3>
              <form onSubmit={login}>
                <input placeholder="Username" value={loginUsername} onChange={e=>setLoginUsername(e.target.value)} required />
                <input placeholder="Password" type="password" value={loginPassword} onChange={e=>setLoginPassword(e.target.value)} required />
                {loginError && <div className="error-message">{loginError}</div>}
                <button type="submit">Login</button>
              </form>
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="app">
      <header className="header">
        <h1>🔌 Energy Management System</h1>
        <div className="header-actions">
          <nav className="nav">
            <button 
              className={view === 'devices' ? 'active' : ''} 
              onClick={() => setView('devices')}
            >
              Devices
            </button>
            {isAdmin && (
              <button 
                className={view === 'users' ? 'active' : ''} 
                onClick={() => setView('users')}
              >
                Users
              </button>
            )}
            {isAdmin && (
              <button 
                className={view === 'provisioning' ? 'active' : ''} 
                onClick={() => setView('provisioning')}
              >
                Provisioning
              </button>
            )}
            {isAdmin && (
              <button 
                className={view === 'firmware' ? 'active' : ''} 
                onClick={() => setView('firmware')}
              >
                Firmware
              </button>
            )}
            <button 
              className={view === 'profile' ? 'active' : ''} 
              onClick={() => setView('profile')}
            >
              Profile
            </button>
          </nav>
          {username && <span className="user-info">User: {username}</span>}
          <button onClick={logout} className="logout-btn">Logout</button>
        </div>
      </header>

      <main className="main-content">
        {view === 'devices' && <DevicesView token={token} />}
        {view === 'users' && isAdmin && <UsersView token={token} isAdmin={isAdmin} register={register} registerUsername={registerUsername} setRegisterUsername={setRegisterUsername} registerPassword={registerPassword} setRegisterPassword={setRegisterPassword} />}
        {view === 'provisioning' && isAdmin && <ProvisioningView token={token} />}
        {view === 'firmware' && isAdmin && <FirmwareView token={token} />}
        {view === 'profile' && <ProfileView token={token} />}
      </main>
    </div>
  )
}

function DevicesView({token}) {
  const [devices, setDevices] = useState([])
  const [selectedDevice, setSelectedDevice] = useState(null)
  const [telemetry, setTelemetry] = useState([])
  const [showAddDevice, setShowAddDevice] = useState(false)
  const [newDeviceMac, setNewDeviceMac] = useState('')
  const [newDeviceName, setNewDeviceName] = useState('')

  useEffect(() => {
    loadDevices()
    const interval = setInterval(loadDevices, 5000) // Refresh every 5 seconds
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    if (selectedDevice) {
      loadTelemetry(selectedDevice.id)
    }
  }, [selectedDevice])

  async function loadDevices() {
    const res = await fetch(`${API_BASE}/api/devices`)
    if (res.ok) {
      const data = await res.json()
      setDevices(data)
    }
  }

  async function loadTelemetry(deviceId) {
    const res = await fetch(`${API_BASE}/api/devices/${deviceId}/telemetry?limit=50`)
    if (res.ok) {
      const data = await res.json()
      setTelemetry(data)
    }
  }

  async function addDevice(e) {
    e.preventDefault()
    const res = await fetch(`${API_BASE}/api/devices`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        mac_address: newDeviceMac,
        name: newDeviceName || undefined
      })
    })
    if (res.ok) {
      const device = await res.json()
      alert(`Device added!\n\nMAC: ${device.mac_address}\nMQTT Username: ${device.mqtt_username}\nMQTT Password: ${device.mqtt_password}\n\nSave these credentials for configuring the ESP32!`)
      setNewDeviceMac('')
      setNewDeviceName('')
      setShowAddDevice(false)
      loadDevices()
    } else {
      const err = await res.json()
      alert('Error: ' + (err.detail || 'Failed to add device'))
    }
  }

  async function deleteDevice(deviceId) {
    if (!confirm('Are you sure you want to delete this device?')) return
    const res = await fetch(`${API_BASE}/api/devices/${deviceId}`, {method: 'DELETE'})
    if (res.ok) {
      loadDevices()
      if (selectedDevice?.id === deviceId) {
        setSelectedDevice(null)
      }
    }
  }

  async function startOta(deviceId) {
    const res = await fetch(`${API_BASE}/api/devices/${deviceId}/ota/start`, {method: 'POST'})
    if (res.ok) {
      alert('OTA window opened (5 minutes). Upload via ArduinoOTA now.')
      loadDevices()
    } else {
      const err = await res.json().catch(() => ({detail: 'Failed to start OTA'}))
      alert('Error: ' + (err.detail || 'Failed to start OTA'))
    }
  }

  async function stopOta(deviceId) {
    const res = await fetch(`${API_BASE}/api/devices/${deviceId}/ota/stop`, {method: 'POST'})
    if (res.ok) {
      alert('OTA window closed.')
      loadDevices()
    } else {
      const err = await res.json().catch(() => ({detail: 'Failed to stop OTA'}))
      alert('Error: ' + (err.detail || 'Failed to stop OTA'))
    }
  }

  return (
    <div className="devices-view">
      <div className="devices-panel">
        <div className="panel-header">
          <h2>Devices ({devices.length})</h2>
          <button onClick={() => setShowAddDevice(!showAddDevice)}>+ Add Device</button>
        </div>

        {showAddDevice && (
          <div className="add-device-form">
            <form onSubmit={addDevice}>
              <input 
                placeholder="MAC Address (e.g., AA:BB:CC:DD:EE:FF)" 
                value={newDeviceMac}
                onChange={e => setNewDeviceMac(e.target.value)}
                required
              />
              <input 
                placeholder="Device Name (optional)" 
                value={newDeviceName}
                onChange={e => setNewDeviceName(e.target.value)}
              />
              <div className="form-actions">
                <button type="submit">Add</button>
                <button type="button" onClick={() => setShowAddDevice(false)} className="secondary">Cancel</button>
              </div>
            </form>
          </div>
        )}

        <div className="device-list">
          {devices.map(device => (
            <div 
              key={device.id} 
              className={`device-card ${selectedDevice?.id === device.id ? 'selected' : ''} ${device.is_online ? 'online' : 'offline'}`}
              onClick={() => setSelectedDevice(device)}
            >
              <div className="device-header">
                <span className="device-name">{device.name}</span>
                <span className={`status-badge ${device.is_online ? 'online' : 'offline'}`}>
                  {device.is_online ? '● Online' : '○ Offline'}
                </span>
              </div>
              <div className="device-info">
                <div>MAC: {device.mac_address}</div>
                <div>Private IP: {device.private_ip || device.ip_address || 'N/A'}</div>
                <div>Public IP: {device.public_ip || 'N/A'}</div>
                <div>FW: {device.firmware_version || 'Unknown'}</div>
                {device.update_needed && <div className="update-badge">⚠ Update Available</div>}
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="detail-panel">
        {selectedDevice ? (
          <>
            <div className="panel-header">
              <h2>{selectedDevice.name}</h2>
              <button onClick={() => deleteDevice(selectedDevice.id)} className="danger">Delete</button>
            </div>

            <div className="device-details">
              <div className="detail-section">
                <h3>Device Information</h3>
                <table>
                  <tbody>
                    <tr><td>MAC Address:</td><td>{selectedDevice.mac_address}</td></tr>
                    <tr><td>Private IP:</td><td>{selectedDevice.private_ip || selectedDevice.ip_address || 'N/A'}</td></tr>
                    <tr><td>Public IP:</td><td>{selectedDevice.public_ip || 'N/A'}</td></tr>
                    <tr><td>Status:</td><td className={selectedDevice.is_online ? 'text-success' : 'text-danger'}>{selectedDevice.is_online ? 'Online' : 'Offline'}</td></tr>
                    <tr><td>Firmware:</td><td>{selectedDevice.firmware_version || 'Unknown'}</td></tr>
                    <tr><td>Update Needed:</td><td>{selectedDevice.update_needed ? 'Yes ⚠' : 'No'}</td></tr>
                    <tr><td>Last Seen:</td><td>{selectedDevice.last_seen ? new Date(selectedDevice.last_seen).toLocaleString() : 'Never'}</td></tr>
                    <tr><td>MQTT User:</td><td><code>{selectedDevice.mqtt_username}</code></td></tr>
                  </tbody>
                </table>
                <div className="device-actions">
                  <button onClick={() => startOta(selectedDevice.id)} className="primary">
                    <span>🚀</span> Start OTA Window
                  </button>
                  <button onClick={() => stopOta(selectedDevice.id)} className="secondary">
                    <span>⏹</span> Stop OTA Window
                  </button>
                </div>
              </div>

              <div className="detail-section">
                <h3>Latest Telemetry</h3>
                {telemetry.length > 0 ? (
                  <>
                    <div className="telemetry-current">
                      <div className="metric">
                        <div className="metric-label">Voltage</div>
                        <div className="metric-value">{telemetry[0].voltage?.toFixed(2)} V</div>
                      </div>
                      <div className="metric">
                        <div className="metric-label">Current</div>
                        <div className="metric-value">{telemetry[0].current?.toFixed(2)} A</div>
                      </div>
                      <div className="metric">
                        <div className="metric-label">Power</div>
                        <div className="metric-value">{telemetry[0].power?.toFixed(2)} W</div>
                      </div>
                    </div>
                    
                    <h4>Recent Readings</h4>
                    <div className="telemetry-history">
                      <table>
                        <thead>
                          <tr>
                            <th>Time</th>
                            <th>Voltage (V)</th>
                            <th>Current (A)</th>
                            <th>Power (W)</th>
                          </tr>
                        </thead>
                        <tbody>
                          {telemetry.slice(0, 10).map(t => (
                            <tr key={t.id}>
                              <td>{new Date(t.timestamp).toLocaleTimeString()}</td>
                              <td>{t.voltage?.toFixed(2)}</td>
                              <td>{t.current?.toFixed(2)}</td>
                              <td>{t.power?.toFixed(2)}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </>
                ) : (
                  <p>No telemetry data available</p>
                )}
              </div>
            </div>
          </>
        ) : (
          <div className="no-selection">
            <p>Select a device to view details</p>
          </div>
        )}
      </div>
    </div>
  )
}

function UsersView({register, registerUsername, setRegisterUsername, registerPassword, setRegisterPassword}) {
  const [users, setUsers] = useState([])

  useEffect(() => {
    loadUsers()
  }, [])

  async function loadUsers() {
    const res = await fetch(`${API_BASE}/api/users`)
    if (res.ok) {
      const data = await res.json()
      setUsers(data)
    }
  }

  async function deleteUser(userId) {
    if (!confirm('Are you sure you want to delete this user?')) return
    const res = await fetch(`${API_BASE}/api/users/${userId}`, {method: 'DELETE'})
    if (res.ok) {
      loadUsers()
    }
  }

  return (
    <div className="users-view">
      <div className="upload-section">
        <h2>Add New User</h2>
        <form onSubmit={register} className="upload-form">
          <div className="form-group">
            <label>Username</label>
            <input 
              type="text"
              placeholder="Enter username"
              value={registerUsername}
              onChange={e => setRegisterUsername(e.target.value)}
              required
            />
          </div>
          <div className="form-group">
            <label>Password</label>
            <input 
              type="password"
              placeholder="Enter password"
              value={registerPassword}
              onChange={e => setRegisterPassword(e.target.value)}
              required
            />
          </div>
          <button type="submit">Create User</button>
        </form>
      </div>

      <div className="users-list-section">
        <h2>System Users</h2>
        <div className="users-list">
          {users.map(user => (
            <div key={user.id} className={`user-card ${user.is_admin ? 'admin' : ''}`}>
              <div className="user-header">
                <div>
                  <h3>{user.username}</h3>
                  {user.is_admin && <span className="admin-badge">Admin</span>}
                </div>
                {!user.is_admin && (
                  <button onClick={() => deleteUser(user.id)} className="danger-sm">Delete</button>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

function ProfileView({token}) {
  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  async function changePassword(e) {
    e.preventDefault()
    setMessage('')
    setError('')

    if (newPassword !== confirmPassword) {
      setError('New passwords do not match')
      return
    }

    if (newPassword.length < 4) {
      setError('Password must be at least 4 characters long')
      return
    }

    const res = await fetch(`${API_BASE}/api/auth/change-password`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        current_password: currentPassword,
        new_password: newPassword
      })
    })

    if (res.ok) {
      setMessage('Password changed successfully!')
      setCurrentPassword('')
      setNewPassword('')
      setConfirmPassword('')
    } else {
      const data = await res.json()
      setError(data.detail || 'Failed to change password')
    }
  }

  return (
    <div className="profile-view">
      <div className="upload-section">
        <h2>Change Password</h2>
        <form onSubmit={changePassword} className="upload-form">
          <div className="form-group">
            <label>Current Password</label>
            <input 
              type="password"
              placeholder="Enter current password"
              value={currentPassword}
              onChange={e => setCurrentPassword(e.target.value)}
              required
            />
          </div>
          <div className="form-group">
            <label>New Password</label>
            <input 
              type="password"
              placeholder="Enter new password"
              value={newPassword}
              onChange={e => setNewPassword(e.target.value)}
              required
            />
          </div>
          <div className="form-group">
            <label>Confirm New Password</label>
            <input 
              type="password"
              placeholder="Confirm new password"
              value={confirmPassword}
              onChange={e => setConfirmPassword(e.target.value)}
              required
            />
          </div>
          {error && <div className="error-message">{error}</div>}
          {message && <div className="success-message">{message}</div>}
          <button type="submit">Change Password</button>
        </form>
      </div>
    </div>
  )
}

function ProvisioningView({token}) {
  const [pendingDevices, setPendingDevices] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    loadPendingDevices()
    const interval = setInterval(loadPendingDevices, 5000) // Refresh every 5 seconds
    return () => clearInterval(interval)
  }, [])

  async function loadPendingDevices() {
    const res = await fetch(`${API_BASE}/api/provisioning/pending`)
    if (res.ok) {
      const data = await res.json()
      setPendingDevices(data)
    }
  }

  async function approveDevice(deviceId) {
    setLoading(true)
    const res = await fetch(`${API_BASE}/api/provisioning/approve/${deviceId}`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    if (res.ok) {
      const data = await res.json()
      alert(`Device approved!\n\nMQTT Username: ${data.mqtt_username}\n\nThe device will receive its credentials automatically.`)
      loadPendingDevices()
    } else {
      alert('Failed to approve device')
    }
    setLoading(false)
  }

  async function rejectDevice(deviceId) {
    if (!confirm('Are you sure you want to reject this device?')) return
    
    setLoading(true)
    const res = await fetch(`${API_BASE}/api/provisioning/reject/${deviceId}`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    if (res.ok) {
      alert('Device rejected')
      loadPendingDevices()
    } else {
      alert('Failed to reject device')
    }
    setLoading(false)
  }

  return (
    <div className="provisioning-view">
      <div className="provisioning-section">
        <h2>Pending Device Approvals</h2>
        {pendingDevices.length === 0 ? (
          <div className="no-pending">
            <p>📋 No devices waiting for approval</p>
            <small>Devices will appear here when they request provisioning</small>
          </div>
        ) : (
          <div className="pending-devices-list">
            {pendingDevices.map(device => (
              <div key={device.id} className="pending-device-card">
                <div className="device-info">
                  <h3>{device.name}</h3>
                  <div className="device-details">
                    <div><strong>MAC Address:</strong> <code>{device.mac_address}</code></div>
                    <div><strong>Requested:</strong> {new Date(device.created_at).toLocaleString()}</div>
                  </div>
                </div>
                <div className="device-actions">
                  <button 
                    onClick={() => approveDevice(device.id)} 
                    className="approve-btn"
                    disabled={loading}
                  >
                    ✓ Approve
                  </button>
                  <button 
                    onClick={() => rejectDevice(device.id)} 
                    className="reject-btn"
                    disabled={loading}
                  >
                    ✕ Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
      
      <div className="provisioning-info">
        <h3>How Device Provisioning Works</h3>
        <ol>
          <li>Device connects to WiFi and requests provisioning</li>
          <li>Device appears in this list with its MAC address</li>
          <li>Admin reviews and approves/rejects the device</li>
          <li>Approved devices receive unique MQTT credentials</li>
          <li>Device automatically connects to MQTT broker</li>
        </ol>
      </div>
    </div>
  )
}

function FirmwareView({token}) {
  const [firmwareList, setFirmwareList] = useState([])
  const [uploadVersion, setUploadVersion] = useState('')
  const [uploadDescription, setUploadDescription] = useState('')
  const [uploadFile, setUploadFile] = useState(null)
  const [isLatest, setIsLatest] = useState(false)
  const [uploading, setUploading] = useState(false)

  useEffect(() => {
    loadFirmware()
  }, [])

  async function loadFirmware() {
    const res = await fetch(`${API_BASE}/api/firmware`)
    if (res.ok) {
      const data = await res.json()
      setFirmwareList(data)
    }
  }

  async function handleUpload(e) {
    e.preventDefault()
    if (!uploadFile) {
      alert('Please select a file')
      return
    }

    setUploading(true)
    const formData = new FormData()
    formData.append('file', uploadFile)
    formData.append('version', uploadVersion)
    if (uploadDescription) formData.append('description', uploadDescription)
    formData.append('is_latest', isLatest)

    const res = await fetch(`${API_BASE}/api/firmware/upload?version=${uploadVersion}&is_latest=${isLatest}&description=${encodeURIComponent(uploadDescription || '')}`, {
      method: 'POST',
      body: formData
    })

    setUploading(false)

    if (res.ok) {
      alert('Firmware uploaded successfully')
      setUploadVersion('')
      setUploadDescription('')
      setUploadFile(null)
      setIsLatest(false)
      document.getElementById('file-input').value = ''
      loadFirmware()
    } else {
      const err = await res.json().catch(() => ({detail: 'Upload failed'}))
      alert('Error: ' + (err.detail || 'Upload failed'))
    }
  }

  async function deleteFirmware(firmwareId) {
    if (!confirm('Delete this firmware?')) return
    const res = await fetch(`${API_BASE}/api/firmware/${firmwareId}`, {method: 'DELETE'})
    if (res.ok) {
      loadFirmware()
    }
  }

  async function setAsLatest(firmwareId) {
    const res = await fetch(`${API_BASE}/api/firmware/${firmwareId}/set-latest`, {method: 'PATCH'})
    if (res.ok) {
      loadFirmware()
    }
  }

  return (
    <div className="firmware-view">
      <div className="upload-section">
        <h2>Upload Firmware</h2>
        <form onSubmit={handleUpload} className="firmware-upload-form">
          <div className="form-group">
            <label>Version:</label>
            <input
              type="text"
              placeholder="e.g., 1.0.0"
              value={uploadVersion}
              onChange={e => setUploadVersion(e.target.value)}
              required
            />
          </div>
          
          <div className="form-group">
            <label>Description (optional):</label>
            <textarea
              placeholder="Release notes..."
              value={uploadDescription}
              onChange={e => setUploadDescription(e.target.value)}
            />
          </div>
          
          <div className="form-group">
            <label>Firmware File (.bin):</label>
            <input
              id="file-input"
              type="file"
              accept=".bin"
              onChange={e => setUploadFile(e.target.files[0])}
              required
            />
          </div>
          
          <div className="form-group checkbox-group">
            <label>
              <input
                type="checkbox"
                checked={isLatest}
                onChange={e => setIsLatest(e.target.checked)}
              />
              Mark as latest version
            </label>
          </div>
          
          <button type="submit" disabled={uploading}>
            {uploading ? 'Uploading...' : 'Upload Firmware'}
          </button>
        </form>
      </div>

      <div className="firmware-list-section">
        <h2>Available Firmware ({firmwareList.length})</h2>
        
        {firmwareList.length === 0 ? (
          <div className="empty-state">No firmware uploaded yet</div>
        ) : (
          <div className="firmware-list">
            {firmwareList.map(fw => (
              <div key={fw.id} className="firmware-card">
                <div className="firmware-header">
                  <h3>
                    {fw.version}
                    {fw.is_latest && <span className="latest-badge">Latest</span>}
                  </h3>
                  <div className="firmware-actions">
                    {!fw.is_latest && (
                      <button onClick={() => setAsLatest(fw.id)} className="secondary small">
                        Set as Latest
                      </button>
                    )}
                    <button onClick={() => deleteFirmware(fw.id)} className="danger small">
                      Delete
                    </button>
                  </div>
                </div>
                
                <div className="firmware-details">
                  <div><strong>File:</strong> {fw.filename}</div>
                  <div><strong>Size:</strong> {(fw.file_size / 1024).toFixed(2)} KB</div>
                  <div><strong>Uploaded:</strong> {new Date(fw.uploaded_at).toLocaleString()}</div>
                  {fw.description && (
                    <div><strong>Description:</strong> {fw.description}</div>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
