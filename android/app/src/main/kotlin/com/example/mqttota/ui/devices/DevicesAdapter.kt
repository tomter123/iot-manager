package com.example.mqttota.ui.devices

import android.view.LayoutInflater
import android.view.ViewGroup
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.DiffUtil
import androidx.recyclerview.widget.ListAdapter
import androidx.recyclerview.widget.RecyclerView
import com.example.mqttota.R
import com.example.mqttota.data.model.Device
import com.example.mqttota.databinding.ItemDeviceBinding

class DevicesAdapter(
    private val onDeviceClick: (Device) -> Unit
) : ListAdapter<Device, DevicesAdapter.DeviceViewHolder>(DeviceDiffCallback()) {
    
    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): DeviceViewHolder {
        val binding = ItemDeviceBinding.inflate(LayoutInflater.from(parent.context), parent, false)
        return DeviceViewHolder(binding, onDeviceClick)
    }
    
    override fun onBindViewHolder(holder: DeviceViewHolder, position: Int) {
        holder.bind(getItem(position))
    }
    
    class DeviceViewHolder(
        private val binding: ItemDeviceBinding,
        private val onDeviceClick: (Device) -> Unit
    ) : RecyclerView.ViewHolder(binding.root) {
        
        fun bind(device: Device) {
            binding.deviceNameTextView.text = device.getDisplayName()
            binding.macAddressTextView.text = device.mac_address
            binding.statusTextView.text = device.getStatusText()
            
            // Set status color
            val statusColor = if (device.is_online == true) {
                ContextCompat.getColor(binding.root.context, R.color.status_online)
            } else {
                ContextCompat.getColor(binding.root.context, R.color.status_offline)
            }
            binding.statusTextView.setTextColor(statusColor)
            
            // Set IP address
            binding.ipAddressTextView.text = device.private_ip ?: "N/A"
            
            binding.root.setOnClickListener {
                onDeviceClick(device)
            }
        }
    }
    
    class DeviceDiffCallback : DiffUtil.ItemCallback<Device>() {
        override fun areItemsTheSame(oldItem: Device, newItem: Device): Boolean {
            return oldItem.id == newItem.id
        }
        
        override fun areContentsTheSame(oldItem: Device, newItem: Device): Boolean {
            return oldItem == newItem
        }
    }
}
