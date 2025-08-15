#!/usr/bin/env python3
import json
import matplotlib.pyplot as plt
import numpy as np

# Load the extracted data
with open('/Users/mahdi/Documents/FPGA-Build/extracted_data.json', 'r') as f:
    data = json.load(f)

# Extract NoC latency data
noc_data = data['noc_latency']

# Prepare data for plotting
mesh_sizes = ['2x2', '3x3', '4x4']
mesh_labels = [2, 3, 4]  # For x-axis

# Initialize data structures
packet_avg = []
network_avg = []

# Extract average values for each mesh size
for size in mesh_sizes:
    if size in noc_data:
        packet_avg.append(noc_data[size]['packet_latency']['average'])
        network_avg.append(noc_data[size]['network_latency']['average'])

# Create the plot
plt.figure(figsize=(10, 6))

# Plot simple lines with just packet and network averages
plt.plot(mesh_labels, packet_avg, marker='o', markersize=10, linewidth=2.5,
         label='Packet Latency', color='#2E86AB')

plt.plot(mesh_labels, network_avg, marker='s', markersize=10, linewidth=2.5,
         label='Network Latency', color='#A23B72')

# Add value labels on the points
for i, (x, y) in enumerate(zip(mesh_labels, packet_avg)):
    plt.text(x, y + 0.5, f'{y:.1f}', ha='center', va='bottom', fontsize=10)

for i, (x, y) in enumerate(zip(mesh_labels, network_avg)):
    plt.text(x, y - 0.8, f'{y:.1f}', ha='center', va='top', fontsize=10)

# Customize the plot
plt.xlabel('Mesh Size (NxN)', fontsize=12, fontweight='bold')
plt.ylabel('Average Latency (cycles)', fontsize=12, fontweight='bold')
plt.title('Network-on-Chip Average Latency', fontsize=14, fontweight='bold')

# Set x-axis ticks
plt.xticks(mesh_labels, ['2×2', '3×3', '4×4'])

# Add grid
plt.grid(True, alpha=0.3, linestyle='--')

# Add legend
plt.legend(loc='upper left', fontsize=11)

# Tight layout
plt.tight_layout()

# Save as JPEG
plt.savefig('/Users/mahdi/Documents/FPGA-Build/noc_latency_average.jpg', 
            dpi=300, bbox_inches='tight', format='jpg')

print("✓ Simple NoC average latency chart saved as 'noc_latency_average.jpg'")

plt.show()