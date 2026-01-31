package com.example.mqttota.data.repository

import com.example.mqttota.data.api.RetrofitClient
import com.example.mqttota.data.model.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class MqttOtaRepository(private val preferencesManager: PreferencesManager) {
    
    private fun getApiService() = RetrofitClient.getApiService(preferencesManager.getServerUrl())
    
    suspend fun login(username: String, password: String): Result<LoginResponse> = withContext(Dispatchers.IO) {
        try {
            val response = getApiService().login(LoginRequest(username, password))
            if (response.isSuccessful && response.body() != null) {
                val loginResponse = response.body()!!
                preferencesManager.setAuthToken(loginResponse.access_token)
                preferencesManager.setUsername(loginResponse.username)
                preferencesManager.setIsAdmin(loginResponse.is_admin)
                preferencesManager.setLoggedIn(true)
                Result.success(loginResponse)
            } else {
                Result.failure(Exception("Login failed: ${response.code()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun getDevices(): Result<List<Device>> = withContext(Dispatchers.IO) {
        try {
            val token = preferencesManager.getBearerToken() ?: return@withContext Result.failure(Exception("Not logged in"))
            val response = getApiService().getDevices(token)
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception("Failed to fetch devices: ${response.code()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun getDevice(deviceId: Int): Result<Device> = withContext(Dispatchers.IO) {
        try {
            val token = preferencesManager.getBearerToken() ?: return@withContext Result.failure(Exception("Not logged in"))
            val response = getApiService().getDevice(token, deviceId)
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception("Failed to fetch device: ${response.code()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun approveDevice(deviceId: Int): Result<ProvisioningApprovalResponse> = withContext(Dispatchers.IO) {
        try {
            val token = preferencesManager.getBearerToken() ?: return@withContext Result.failure(Exception("Not logged in"))
            val response = getApiService().approveDevice(token, deviceId)
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception("Failed to approve device: ${response.code()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun rejectDevice(deviceId: Int): Result<MessageResponse> = withContext(Dispatchers.IO) {
        try {
            val token = preferencesManager.getBearerToken() ?: return@withContext Result.failure(Exception("Not logged in"))
            val response = getApiService().rejectDevice(token, deviceId)
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception("Failed to reject device: ${response.code()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun changePassword(currentPassword: String, newPassword: String): Result<MessageResponse> = withContext(Dispatchers.IO) {
        try {
            val token = preferencesManager.getBearerToken() ?: return@withContext Result.failure(Exception("Not logged in"))
            val response = getApiService().changePassword(token, ChangePasswordRequest(currentPassword, newPassword))
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception("Failed to change password: ${response.code()}"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    fun logout() {
        preferencesManager.clearAuthData()
    }
    
    fun isLoggedIn(): Boolean = preferencesManager.isLoggedIn()
    
    fun isAdmin(): Boolean = preferencesManager.isAdmin()
    
    fun getUsername(): String? = preferencesManager.getUsername()
}
