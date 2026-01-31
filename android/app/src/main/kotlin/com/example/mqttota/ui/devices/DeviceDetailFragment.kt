package com.example.mqttota.ui.devices

import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import androidx.fragment.app.Fragment
import com.example.mqttota.data.model.Device
import com.example.mqttota.databinding.FragmentDeviceDetailBinding
import java.text.SimpleDateFormat
import java.util.*

class DeviceDetailFragment : Fragment() {
    
    private var _binding: FragmentDeviceDetailBinding? = null
    private val binding get() = _binding!!
    
    private lateinit var device: Device
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        arguments?.let {
            device = it.getParcelable(ARG_DEVICE)!!
        }
    }
    
    override fun onCreateView(inflater: LayoutInflater, container: ViewGroup?, savedInstanceState: Bundle?): View {
        _binding = FragmentDeviceDetailBinding.inflate(inflater, container, false)
        return binding.root
    }
    
    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)
        displayDeviceDetails()
    }
    
    private fun displayDeviceDetails() {
        binding.apply {
            deviceNameTextView.text = device.getDisplayName()
            macAddressValue.text = device.mac_address
            statusValue.text = device.getStatusText()
            privateIpValue.text = device.private_ip ?: "N/A"
            publicIpValue.text = device.public_ip ?: "N/A"
            firmwareVersionValue.text = device.firmware_version ?: "Unknown"
            updateNeededValue.text = if (device.update_needed == true) "Yes" else "No"
            mqttUsernameValue.text = device.mqtt_username ?: "N/A"
            
            // Format last seen time
            lastSeenValue.text = device.last_seen?.let { formatDateTime(it) } ?: "Never"
            
            // Format created at time
            createdAtValue.text = device.created_at?.let { formatDateTime(it) } ?: "N/A"
        }
    }
    
    private fun formatDateTime(dateTimeString: String): String {
        return try {
            val inputFormat = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss.SSSSSS", Locale.US)
            val outputFormat = SimpleDateFormat("MMM dd, yyyy HH:mm:ss", Locale.US)
            val date = inputFormat.parse(dateTimeString)
            outputFormat.format(date ?: Date())
        } catch (e: Exception) {
            dateTimeString
        }
    }
    
    override fun onDestroyView() {
        super.onDestroyView()
        _binding = null
    }
    
    companion object {
        private const val ARG_DEVICE = "device"
        
        fun newInstance(device: Device) = DeviceDetailFragment().apply {
            arguments = Bundle().apply {
                putParcelable(ARG_DEVICE, device)
            }
        }
    }
}
