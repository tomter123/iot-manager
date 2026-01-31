package com.example.mqttota.ui.devices

import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.Toast
import androidx.fragment.app.Fragment
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import com.example.mqttota.MqttOtaApplication
import com.example.mqttota.databinding.FragmentDevicesBinding
import kotlinx.coroutines.launch

class DevicesFragment : Fragment() {
    
    private var _binding: FragmentDevicesBinding? = null
    private val binding get() = _binding!!
    
    private val repository by lazy { (requireActivity().application as MqttOtaApplication).repository }
    private lateinit var adapter: DevicesAdapter
    
    override fun onCreateView(inflater: LayoutInflater, container: ViewGroup?, savedInstanceState: Bundle?): View {
        _binding = FragmentDevicesBinding.inflate(inflater, container, false)
        return binding.root
    }
    
    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)
        
        setupRecyclerView()
        setupSwipeRefresh()
        loadDevices()
    }
    
    private fun setupRecyclerView() {
        adapter = DevicesAdapter { device ->
            // Navigate to device details
            val fragment = DeviceDetailFragment.newInstance(device)
            parentFragmentManager.beginTransaction()
                .replace(com.example.mqttota.R.id.container, fragment)
                .addToBackStack(null)
                .commit()
        }
        
        binding.recyclerView.apply {
            layoutManager = LinearLayoutManager(context)
            adapter = this@DevicesFragment.adapter
        }
    }
    
    private fun setupSwipeRefresh() {
        binding.swipeRefreshLayout.setOnRefreshListener {
            loadDevices()
        }
    }
    
    private fun loadDevices() {
        binding.swipeRefreshLayout.isRefreshing = true
        
        lifecycleScope.launch {
            val result = repository.getDevices()
            
            result.onSuccess { devices ->
                adapter.submitList(devices.filter { it.provisioning_status == "approved" })
                binding.swipeRefreshLayout.isRefreshing = false
            }.onFailure { error ->
                Toast.makeText(context, "Failed to load devices: ${error.message}", Toast.LENGTH_SHORT).show()
                binding.swipeRefreshLayout.isRefreshing = false
            }
        }
    }
    
    override fun onDestroyView() {
        super.onDestroyView()
        _binding = null
    }
}
