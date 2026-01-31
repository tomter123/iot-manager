package com.example.mqttota.ui.settings

import android.os.Bundle
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import com.example.mqttota.MqttOtaApplication
import com.example.mqttota.databinding.ActivitySettingsBinding

class SettingsActivity : AppCompatActivity() {
    
    private lateinit var binding: ActivitySettingsBinding
    private val preferencesManager by lazy { (application as MqttOtaApplication).preferencesManager }
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivitySettingsBinding.inflate(layoutInflater)
        setContentView(binding.root)
        
        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        supportActionBar?.title = "Settings"
        
        setupViews()
    }
    
    private fun setupViews() {
        binding.serverUrlEditText.setText(preferencesManager.getServerUrl())
        
        binding.saveButton.setOnClickListener {
            val newUrl = binding.serverUrlEditText.text.toString().trim()
            
            if (newUrl.isEmpty()) {
                Toast.makeText(this, "Server URL cannot be empty", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }
            
            // Validate URL format
            if (!newUrl.startsWith("http://") && !newUrl.startsWith("https://")) {
                Toast.makeText(this, "URL must start with http:// or https://", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }
            
            preferencesManager.setServerUrl(newUrl)
            Toast.makeText(this, "Server URL saved", Toast.LENGTH_SHORT).show()
            finish()
        }
    }
    
    override fun onSupportNavigateUp(): Boolean {
        finish()
        return true
    }
}
