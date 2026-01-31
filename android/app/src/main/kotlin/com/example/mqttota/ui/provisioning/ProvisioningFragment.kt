package com.example.mqttota.ui.provisioning

import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.fragment.app.Fragment
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import com.example.mqttota.MqttOtaApplication
import com.example.mqttota.databinding.FragmentProvisioningBinding
import kotlinx.coroutines.launch

class ProvisioningFragment : Fragment() {
    
    private var _binding: FragmentProvisioningBinding? = null
    private val binding get() = _binding!!
    
    private val repository by lazy { (requireActivity().application as MqttOtaApplication).repository }
    private lateinit var adapter: ProvisioningAdapter
    
    override fun onCreateView(inflater: LayoutInflater, container: ViewGroup?, savedInstanceState: Bundle?): View {
        _binding = FragmentProvisioningBinding.inflate(inflater, container, false)
        return binding.root
    }
    
    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)
        
        setupRecyclerView()
        setupSwipeRefresh()
        loadPendingDevices()
    }
    
    private fun setupRecyclerView() {
        adapter = ProvisioningAdapter(
            onApprove = { device ->
                AlertDialog.Builder(requireContext())
                    .setTitle("Approve Device")
                    .setMessage("Approve device ${device.mac_address}?")
                    .setPositiveButton("Approve") { _, _ ->
                        approveDevice(device.id)
                    }
                    .setNegativeButton("Cancel", null)
                    .show()
            },
            onReject = { device ->
                AlertDialog.Builder(requireContext())
                    .setTitle("Reject Device")
                    .setMessage("Reject device ${device.mac_address}?")
                    .setPositiveButton("Reject") { _, _ ->
                        rejectDevice(device.id)
                    }
                    .setNegativeButton("Cancel", null)
                    .show()
            }
        )
        
        binding.recyclerView.apply {
            layoutManager = LinearLayoutManager(context)
            adapter = this@ProvisioningFragment.adapter
        }
    }
    
    private fun setupSwipeRefresh() {
        binding.swipeRefreshLayout.setOnRefreshListener {
            loadPendingDevices()
        }
    }
    
    private fun loadPendingDevices() {
        binding.swipeRefreshLayout.isRefreshing = true
        
        lifecycleScope.launch {
            val result = repository.getDevices()
            
            result.onSuccess { devices ->
                val pendingDevices = devices.filter { it.provisioning_status == "pending" }
                adapter.submitList(pendingDevices)
                
                // Show empty state if no pending devices
                if (pendingDevices.isEmpty()) {
                    binding.emptyStateTextView.visibility = View.VISIBLE
                    binding.recyclerView.visibility = View.GONE
                } else {
                    binding.emptyStateTextView.visibility = View.GONE
                    binding.recyclerView.visibility = View.VISIBLE
                }
                
                binding.swipeRefreshLayout.isRefreshing = false
            }.onFailure { error ->
                Toast.makeText(context, "Failed to load devices: ${error.message}", Toast.LENGTH_SHORT).show()
                binding.swipeRefreshLayout.isRefreshing = false
            }
        }
    }
    
    private fun approveDevice(deviceId: Int) {
        lifecycleScope.launch {
            val result = repository.approveDevice(deviceId)
            
            result.onSuccess {
                Toast.makeText(context, "Device approved", Toast.LENGTH_SHORT).show()
                loadPendingDevices()
            }.onFailure { error ->
                Toast.makeText(context, "Failed to approve: ${error.message}", Toast.LENGTH_SHORT).show()
            }
        }
    }
    
    private fun rejectDevice(deviceId: Int) {
        lifecycleScope.launch {
            val result = repository.rejectDevice(deviceId)
            
            result.onSuccess {
                Toast.makeText(context, "Device rejected", Toast.LENGTH_SHORT).show()
                loadPendingDevices()
            }.onFailure { error ->
                Toast.makeText(context, "Failed to reject: ${error.message}", Toast.LENGTH_SHORT).show()
            }
        }
    }
    
    override fun onDestroyView() {
        super.onDestroyView()
        _binding = null
    }
}
