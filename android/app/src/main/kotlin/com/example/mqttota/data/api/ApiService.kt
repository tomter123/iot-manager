package com.example.mqttota.data.api

import com.example.mqttota.data.model.*
import retrofit2.Response
import retrofit2.http.*

interface ApiService {
    
    @POST("api/auth/login")
    suspend fun login(@Body request: LoginRequest): Response<LoginResponse>
    
    @POST("api/auth/change-password")
    suspend fun changePassword(
        @Header("Authorization") token: String,
        @Body request: ChangePasswordRequest
    ): Response<MessageResponse>
    
    @GET("api/devices")
    suspend fun getDevices(
        @Header("Authorization") token: String
    ): Response<List<Device>>
    
    @GET("api/devices/{id}")
    suspend fun getDevice(
        @Header("Authorization") token: String,
        @Path("id") deviceId: Int
    ): Response<Device>
    
    @POST("api/provisioning/approve/{id}")
    suspend fun approveDevice(
        @Header("Authorization") token: String,
        @Path("id") deviceId: Int
    ): Response<ProvisioningApprovalResponse>
    
    @POST("api/provisioning/reject/{id}")
    suspend fun rejectDevice(
        @Header("Authorization") token: String,
        @Path("id") deviceId: Int
    ): Response<MessageResponse>
}
