package com.example.mqttota.ui.provisioning

import android.view.LayoutInflater
import android.view.ViewGroup
import androidx.recyclerview.widget.DiffUtil
import androidx.recyclerview.widget.ListAdapter
import androidx.recyclerview.widget.RecyclerView
import com.example.mqttota.data.model.Device
import com.example.mqttota.databinding.ItemProvisioningBinding

class ProvisioningAdapter(
    private val onApprove: (Device) -> Unit,
    private val onReject: (Device) -> Unit
) : ListAdapter<Device, ProvisioningAdapter.ProvisioningViewHolder>(DeviceDiffCallback()) {
    
    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): ProvisioningViewHolder {
        val binding = ItemProvisioningBinding.inflate(LayoutInflater.from(parent.context), parent, false)
        return ProvisioningViewHolder(binding, onApprove, onReject)
    }
    
    override fun onBindViewHolder(holder: ProvisioningViewHolder, position: Int) {
        holder.bind(getItem(position))
    }
    
    class ProvisioningViewHolder(
        private val binding: ItemProvisioningBinding,
        private val onApprove: (Device) -> Unit,
        private val onReject: (Device) -> Unit
    ) : RecyclerView.ViewHolder(binding.root) {
        
        fun bind(device: Device) {
            binding.deviceNameTextView.text = device.getDisplayName()
            binding.macAddressTextView.text = device.mac_address
            binding.statusTextView.text = device.getProvisioningStatusText()
            
            binding.approveButton.setOnClickListener {
                onApprove(device)
            }
            
            binding.rejectButton.setOnClickListener {
                onReject(device)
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
