package com.example.mqttota.data.model

import android.os.Parcelable
import kotlinx.parcelize.Parcelize

@Parcelize
data class Device(
    val id: Int,
    val mac_address: String,
    val name: String?,
    val ip_address: String?,
    val private_ip: String?,
    val public_ip: String?,
    val firmware_version: String?,
    val is_online: Boolean?,
    val last_seen: String?,
    val update_needed: Boolean?,
    val mqtt_username: String?,
    val provisioning_status: String,
    val created_at: String?
) : Parcelable {
    fun getDisplayName(): String = name ?: "Device-${mac_address.takeLast(8)}"
    
    fun getStatusText(): String = when {
        is_online == true -> "Online"
        else -> "Offline"
    }
    
    fun getProvisioningStatusText(): String = when (provisioning_status) {
        "approved" -> "Approved"
        "pending" -> "Pending"
        "rejected" -> "Rejected"
        else -> "Unknown"
    }
}

@Parcelize
data class DeviceListResponse(
    val devices: List<Device>? = null
) : Parcelable

data class LoginRequest(
    val username: String,
    val password: String
)

data class LoginResponse(
    val access_token: String,
    val token_type: String = "bearer",
    val is_admin: Boolean,
    val username: String
)

data class ChangePasswordRequest(
    val current_password: String,
    val new_password: String
)

data class MessageResponse(
    val message: String
)

data class ProvisioningApprovalResponse(
    val message: String,
    val device_id: Int,
    val mqtt_username: String
)
