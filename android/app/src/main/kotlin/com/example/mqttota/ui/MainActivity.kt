package com.example.mqttota.ui

import android.content.Intent
import android.os.Bundle
import android.view.Menu
import android.view.MenuItem
import androidx.appcompat.app.AppCompatActivity
import androidx.fragment.app.Fragment
import com.example.mqttota.MqttOtaApplication
import com.example.mqttota.R
import com.example.mqttota.databinding.ActivityMainBinding
import com.example.mqttota.ui.devices.DevicesFragment
import com.example.mqttota.ui.login.LoginActivity
import com.example.mqttota.ui.provisioning.ProvisioningFragment
import com.google.android.material.navigation.NavigationBarView

class MainActivity : AppCompatActivity() {
    
    private lateinit var binding: ActivityMainBinding
    private val repository by lazy { (application as MqttOtaApplication).repository }
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        
        // Check if user is logged in
        if (!repository.isLoggedIn()) {
            startActivity(Intent(this, LoginActivity::class.java))
            finish()
            return
        }
        
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        
        setupBottomNavigation()
        
        // Show devices fragment by default
        if (savedInstanceState == null) {
            loadFragment(DevicesFragment())
        }
    }
    
    private fun setupBottomNavigation() {
        binding.bottomNavigation.setOnItemSelectedListener(
            NavigationBarView.OnItemSelectedListener { item ->
                when (item.itemId) {
                    R.id.navigation_devices -> {
                        loadFragment(DevicesFragment())
                        return@OnItemSelectedListener true
                    }
                    R.id.navigation_provisioning -> {
                        if (repository.isAdmin()) {
                            loadFragment(ProvisioningFragment())
                            return@OnItemSelectedListener true
                        } else {
                            return@OnItemSelectedListener false
                        }
                    }
                }
                false
            }
        )
        
        // Hide provisioning tab if not admin
        if (!repository.isAdmin()) {
            binding.bottomNavigation.menu.removeItem(R.id.navigation_provisioning)
        }
    }
    
    private fun loadFragment(fragment: Fragment) {
        supportFragmentManager.beginTransaction()
            .replace(R.id.container, fragment)
            .commit()
    }
    
    override fun onCreateOptionsMenu(menu: Menu?): Boolean {
        menuInflater.inflate(R.menu.main_menu, menu)
        return true
    }
    
    override fun onOptionsItemSelected(item: MenuItem): Boolean {
        return when (item.itemId) {
            R.id.action_settings -> {
                startActivity(Intent(this, com.example.mqttota.ui.settings.SettingsActivity::class.java))
                true
            }
            R.id.action_logout -> {
                repository.logout()
                startActivity(Intent(this, LoginActivity::class.java))
                finish()
                true
            }
            else -> super.onOptionsItemSelected(item)
        }
    }
}
