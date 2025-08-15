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
packet_min = []
packet_max = []
network_avg = []
network_min = []
network_max = []
flit_avg = []
flit_min = []
flit_max = []

# Extract values for each mesh size
for size in mesh_sizes:
    if size in noc_data:
        # Packet latency
        packet_avg.append(noc_data[size]['packet_latency']['average'])
        packet_min.append(noc_data[size]['packet_latency']['minimum'])
        packet_max.append(noc_data[size]['packet_latency']['maximum'])
        
        # Network latency
        network_avg.append(noc_data[size]['network_latency']['average'])
        network_min.append(noc_data[size]['network_latency']['minimum'])
        network_max.append(noc_data[size]['network_latency']['maximum'])
        
        # Flit latency
        flit_avg.append(noc_data[size]['flit_latency']['average'])
        flit_min.append(noc_data[size]['flit_latency']['minimum'])
        flit_max.append(noc_data[size]['flit_latency']['maximum'])

# Calculate error bars (distance from average to min/max)
packet_errors = [[avg - min_val for avg, min_val in zip(packet_avg, packet_min)],
                 [max_val - avg for avg, max_val in zip(packet_avg, packet_max)]]

network_errors = [[avg - min_val for avg, min_val in zip(network_avg, network_min)],
                  [max_val - avg for avg, max_val in zip(network_avg, network_max)]]

flit_errors = [[avg - min_val for avg, min_val in zip(flit_avg, flit_min)],
               [max_val - avg for avg, max_val in zip(flit_avg, flit_max)]]

# Create the plot
plt.figure(figsize=(12, 8))

# Plot lines with error bars
plt.errorbar(mesh_labels, packet_avg, yerr=packet_errors, 
             marker='o', markersize=10, linewidth=2.5, capsize=6, capthick=2,
             label='Packet Latency', color='#2E86AB', elinewidth=2, alpha=0.9)

plt.errorbar(mesh_labels, network_avg, yerr=network_errors,
             marker='s', markersize=10, linewidth=2.5, capsize=6, capthick=2,
             label='Network Latency', color='#A23B72', elinewidth=2, alpha=0.9)

plt.errorbar(mesh_labels, flit_avg, yerr=flit_errors,
             marker='^', markersize=10, linewidth=2.5, capsize=6, capthick=2,
             label='Flit Latency', color='#F18F01', elinewidth=2, alpha=0.9)

# Add value labels on the points
for i, (x, y) in enumerate(zip(mesh_labels, packet_avg)):
    plt.annotate(f'{y:.1f}', (x, y), textcoords="offset points", 
                xytext=(0,10), ha='center', fontsize=9, fontweight='bold')

for i, (x, y) in enumerate(zip(mesh_labels, network_avg)):
    plt.annotate(f'{y:.1f}', (x, y), textcoords="offset points", 
                xytext=(0,-15), ha='center', fontsize=9, fontweight='bold')

for i, (x, y) in enumerate(zip(mesh_labels, flit_avg)):
    plt.annotate(f'{y:.1f}', (x, y), textcoords="offset points", 
                xytext=(15,0), ha='left', fontsize=9, fontweight='bold')

# Customize the plot
plt.xlabel('Mesh Size (NxN)', fontsize=14, fontweight='bold')
plt.ylabel('Latency (cycles)', fontsize=14, fontweight='bold')
plt.title('Network-on-Chip Latency Analysis Across Mesh Sizes', fontsize=16, fontweight='bold', pad=20)

# Set x-axis ticks
plt.xticks(mesh_labels, ['2×2', '3×3', '4×4'], fontsize=12)
plt.yticks(fontsize=11)

# Add grid
plt.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
plt.grid(True, alpha=0.15, which='minor', linestyle=':', linewidth=0.5)
plt.minorticks_on()

# Add legend
plt.legend(loc='upper left', fontsize=12, framealpha=0.95, shadow=True)

# Add a subtle background color
ax = plt.gca()
ax.set_facecolor('#F8F9FA')

# Add min/max range annotations
y_position = 5
for i, size in enumerate(mesh_sizes):
    if size in noc_data:
        pkt_range = packet_max[i] - packet_min[i]
        net_range = network_max[i] - network_min[i]
        flit_range = flit_max[i] - flit_min[i]
        
        # Add a text box with range information
        range_text = f'{size} Ranges:\nPkt: {pkt_range:.1f}\nNet: {net_range:.1f}\nFlit: {flit_range:.1f}'
        plt.text(mesh_labels[i], y_position, range_text, 
                fontsize=8, ha='center', 
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))

# Tight layout
plt.tight_layout()

# Save as JPEG
plt.savefig('/Users/mahdi/Documents/FPGA-Build/noc_latency_linechart.jpg', 
            dpi=300, bbox_inches='tight', format='jpg')

print("✓ NoC latency line chart with error bars saved as 'noc_latency_linechart.jpg'")

# Also create a version with shaded error regions
plt.figure(figsize=(12, 8))

# Plot lines with shaded error regions
plt.plot(mesh_labels, packet_avg, marker='o', markersize=10, linewidth=2.5,
         label='Packet Latency', color='#2E86AB')
plt.fill_between(mesh_labels, packet_min, packet_max, alpha=0.2, color='#2E86AB')

plt.plot(mesh_labels, network_avg, marker='s', markersize=10, linewidth=2.5,
         label='Network Latency', color='#A23B72')
plt.fill_between(mesh_labels, network_min, network_max, alpha=0.2, color='#A23B72')

plt.plot(mesh_labels, flit_avg, marker='^', markersize=10, linewidth=2.5,
         label='Flit Latency', color='#F18F01')
plt.fill_between(mesh_labels, flit_min, flit_max, alpha=0.2, color='#F18F01')

# Add value labels
for i, (x, y) in enumerate(zip(mesh_labels, packet_avg)):
    plt.annotate(f'{y:.1f}', (x, y), textcoords="offset points", 
                xytext=(0,10), ha='center', fontsize=9, fontweight='bold')

for i, (x, y) in enumerate(zip(mesh_labels, network_avg)):
    plt.annotate(f'{y:.1f}', (x, y), textcoords="offset points", 
                xytext=(0,-15), ha='center', fontsize=9, fontweight='bold')

for i, (x, y) in enumerate(zip(mesh_labels, flit_avg)):
    plt.annotate(f'{y:.1f}', (x, y), textcoords="offset points", 
                xytext=(15,0), ha='left', fontsize=9, fontweight='bold')

# Customize
plt.xlabel('Mesh Size (NxN)', fontsize=14, fontweight='bold')
plt.ylabel('Latency (cycles)', fontsize=14, fontweight='bold')
plt.title('Network-on-Chip Latency Trends with Min/Max Ranges', fontsize=16, fontweight='bold', pad=20)

plt.xticks(mesh_labels, ['2×2', '3×3', '4×4'], fontsize=12)
plt.yticks(fontsize=11)

plt.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
plt.minorticks_on()
plt.grid(True, alpha=0.15, which='minor', linestyle=':', linewidth=0.5)

plt.legend(loc='upper left', fontsize=12, framealpha=0.95, shadow=True)

ax = plt.gca()
ax.set_facecolor('#F8F9FA')

plt.tight_layout()

# Save shaded version
plt.savefig('/Users/mahdi/Documents/FPGA-Build/noc_latency_shaded.jpg', 
            dpi=300, bbox_inches='tight', format='jpg')

print("✓ NoC latency chart with shaded ranges saved as 'noc_latency_shaded.jpg'")

plt.show()