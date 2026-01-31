package com.example.mqttota

import android.app.Application

class MqttOtaApplication : Application() {
    
    lateinit var preferencesManager: com.example.mqttota.data.repository.PreferencesManager
        private set
    
    lateinit var repository: com.example.mqttota.data.repository.MqttOtaRepository
        private set
    
    override fun onCreate() {
        super.onCreate()
        instance = this
        preferencesManager = com.example.mqttota.data.repository.PreferencesManager(this)
        repository = com.example.mqttota.data.repository.MqttOtaRepository(preferencesManager)
    }
    
    companion object {
        lateinit var instance: MqttOtaApplication
            private set
    }
}
