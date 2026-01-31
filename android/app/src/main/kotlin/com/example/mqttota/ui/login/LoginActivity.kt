package com.example.mqttota.ui.login

import android.content.Intent
import android.os.Bundle
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.example.mqttota.MqttOtaApplication
import com.example.mqttota.databinding.ActivityLoginBinding
import com.example.mqttota.ui.MainActivity
import kotlinx.coroutines.launch

class LoginActivity : AppCompatActivity() {
    
    private lateinit var binding: ActivityLoginBinding
    private val repository by lazy { (application as MqttOtaApplication).repository }
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityLoginBinding.inflate(layoutInflater)
        setContentView(binding.root)
        
        setupViews()
    }
    
    private fun setupViews() {
        binding.loginButton.setOnClickListener {
            val username = binding.usernameEditText.text.toString().trim()
            val password = binding.passwordEditText.text.toString()
            
            if (username.isEmpty() || password.isEmpty()) {
                Toast.makeText(this, "Please enter username and password", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }
            
            performLogin(username, password)
        }
        
        binding.settingsButton.setOnClickListener {
            startActivity(Intent(this, com.example.mqttota.ui.settings.SettingsActivity::class.java))
        }
    }
    
    private fun performLogin(username: String, password: String) {
        binding.loginButton.isEnabled = false
        binding.usernameEditText.isEnabled = false
        binding.passwordEditText.isEnabled = false
        
        lifecycleScope.launch {
            val result = repository.login(username, password)
            
            result.onSuccess {
                startActivity(Intent(this@LoginActivity, MainActivity::class.java))
                finish()
            }.onFailure { error ->
                Toast.makeText(
                    this@LoginActivity,
                    "Login failed: ${error.message}",
                    Toast.LENGTH_LONG
                ).show()
                
                binding.loginButton.isEnabled = true
                binding.usernameEditText.isEnabled = true
                binding.passwordEditText.isEnabled = true
            }
        }
    }
}
