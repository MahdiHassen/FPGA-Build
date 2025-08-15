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
flit_avg = []

# Extract average values for each mesh size
for size in mesh_sizes:
    if size in noc_data:
        packet_avg.append(noc_data[size]['packet_latency']['average'])
        network_avg.append(noc_data[size]['network_latency']['average'])
        flit_avg.append(noc_data[size]['flit_latency']['average'])

# Create the plot
plt.figure(figsize=(12, 8))

# Plot clean lines without error bars
plt.plot(mesh_labels, packet_avg, marker='o', markersize=12, linewidth=3,
         label='Packet Latency', color='#2E86AB', markeredgewidth=2, markeredgecolor='white')

plt.plot(mesh_labels, network_avg, marker='s', markersize=12, linewidth=3,
         label='Network Latency', color='#A23B72', markeredgewidth=2, markeredgecolor='white')

plt.plot(mesh_labels, flit_avg, marker='^', markersize=12, linewidth=3,
         label='Flit Latency', color='#F18F01', markeredgewidth=2, markeredgecolor='white')

# Add value labels on the points
for i, (x, y) in enumerate(zip(mesh_labels, packet_avg)):
    plt.annotate(f'{y:.2f}', (x, y), textcoords="offset points", 
                xytext=(0,12), ha='center', fontsize=11, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

for i, (x, y) in enumerate(zip(mesh_labels, network_avg)):
    plt.annotate(f'{y:.2f}', (x, y), textcoords="offset points", 
                xytext=(0,-18), ha='center', fontsize=11, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

for i, (x, y) in enumerate(zip(mesh_labels, flit_avg)):
    plt.annotate(f'{y:.2f}', (x, y), textcoords="offset points", 
                xytext=(20,0), ha='left', fontsize=11, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

# Customize the plot
plt.xlabel('Mesh Size (NxN)', fontsize=14, fontweight='bold')
plt.ylabel('Latency (cycles)', fontsize=14, fontweight='bold')
plt.title('Network-on-Chip Average Latency Comparison', fontsize=16, fontweight='bold', pad=20)

# Set x-axis ticks
plt.xticks(mesh_labels, ['2×2', '3×3', '4×4'], fontsize=12)
plt.yticks(fontsize=11)

# Add grid
plt.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
plt.grid(True, alpha=0.15, which='minor', linestyle=':', linewidth=0.5)
plt.minorticks_on()

# Add legend with better styling
plt.legend(loc='upper left', fontsize=12, framealpha=0.95, shadow=True, 
          borderpad=1, columnspacing=2, handlelength=3)

# Add a subtle background color
ax = plt.gca()
ax.set_facecolor('#F8F9FA')

# Add percentage change annotations
for i in range(1, len(mesh_labels)):
    # Calculate percentage changes
    packet_change = ((packet_avg[i] - packet_avg[i-1]) / packet_avg[i-1]) * 100
    network_change = ((network_avg[i] - network_avg[i-1]) / network_avg[i-1]) * 100
    flit_change = ((flit_avg[i] - flit_avg[i-1]) / flit_avg[i-1]) * 100
    
    # Position for annotation (midpoint between mesh sizes)
    x_pos = (mesh_labels[i] + mesh_labels[i-1]) / 2
    
    # Add text showing percentage change
    plt.text(x_pos, packet_avg[i-1] + (packet_avg[i] - packet_avg[i-1])/2,
            f'+{packet_change:.1f}%', ha='center', va='bottom', fontsize=9,
            color='#2E86AB', style='italic')
    
    plt.text(x_pos, network_avg[i-1] + (network_avg[i] - network_avg[i-1])/2,
            f'+{network_change:.1f}%', ha='center', va='top', fontsize=9,
            color='#A23B72', style='italic')

# Set y-axis limits with some padding
y_min = min(min(packet_avg), min(network_avg), min(flit_avg)) * 0.9
y_max = max(max(packet_avg), max(network_avg), max(flit_avg)) * 1.1
plt.ylim(y_min, y_max)

# Tight layout
plt.tight_layout()

# Save as JPEG
plt.savefig('/Users/mahdi/Documents/FPGA-Build/noc_latency_clean.jpg', 
            dpi=300, bbox_inches='tight', format='jpg')

print("✓ Clean NoC latency line chart saved as 'noc_latency_clean.jpg'")

# Create a second version with trend analysis
plt.figure(figsize=(14, 8))

# Create subplots
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

# Left plot - Clean lines
ax1.plot(mesh_labels, packet_avg, marker='o', markersize=12, linewidth=3,
         label='Packet Latency', color='#2E86AB', markeredgewidth=2, markeredgecolor='white')
ax1.plot(mesh_labels, network_avg, marker='s', markersize=12, linewidth=3,
         label='Network Latency', color='#A23B72', markeredgewidth=2, markeredgecolor='white')
ax1.plot(mesh_labels, flit_avg, marker='^', markersize=12, linewidth=3,
         label='Flit Latency', color='#F18F01', markeredgewidth=2, markeredgecolor='white')

# Add trend lines (linear fit)
z_packet = np.polyfit(mesh_labels, packet_avg, 1)
p_packet = np.poly1d(z_packet)
ax1.plot(mesh_labels, p_packet(mesh_labels), "--", color='#2E86AB', alpha=0.5, linewidth=1)

z_network = np.polyfit(mesh_labels, network_avg, 1)
p_network = np.poly1d(z_network)
ax1.plot(mesh_labels, p_network(mesh_labels), "--", color='#A23B72', alpha=0.5, linewidth=1)

z_flit = np.polyfit(mesh_labels, flit_avg, 1)
p_flit = np.poly1d(z_flit)
ax1.plot(mesh_labels, p_flit(mesh_labels), "--", color='#F18F01', alpha=0.5, linewidth=1)

ax1.set_xlabel('Mesh Size (NxN)', fontsize=13, fontweight='bold')
ax1.set_ylabel('Latency (cycles)', fontsize=13, fontweight='bold')
ax1.set_title('Average Latency with Trend Lines', fontsize=14, fontweight='bold')
ax1.set_xticks(mesh_labels)
ax1.set_xticklabels(['2×2', '3×3', '4×4'], fontsize=11)
ax1.grid(True, alpha=0.3, linestyle='--')
ax1.legend(loc='upper left', fontsize=11)
ax1.set_facecolor('#F8F9FA')

# Right plot - Normalized scaling
normalized_packet = [p/packet_avg[0] for p in packet_avg]
normalized_network = [n/network_avg[0] for n in network_avg]
normalized_flit = [f/flit_avg[0] for f in flit_avg]

ax2.plot(mesh_labels, normalized_packet, marker='o', markersize=12, linewidth=3,
         label='Packet Latency', color='#2E86AB', markeredgewidth=2, markeredgecolor='white')
ax2.plot(mesh_labels, normalized_network, marker='s', markersize=12, linewidth=3,
         label='Network Latency', color='#A23B72', markeredgewidth=2, markeredgecolor='white')
ax2.plot(mesh_labels, normalized_flit, marker='^', markersize=12, linewidth=3,
         label='Flit Latency', color='#F18F01', markeredgewidth=2, markeredgecolor='white')

# Add reference line at 1.0
ax2.axhline(y=1.0, color='gray', linestyle=':', alpha=0.5)

# Add scaling factor labels
for i, (x, y) in enumerate(zip(mesh_labels, normalized_packet)):
    ax2.annotate(f'{y:.2f}x', (x, y), textcoords="offset points", 
                xytext=(0,10), ha='center', fontsize=10, fontweight='bold')

ax2.set_xlabel('Mesh Size (NxN)', fontsize=13, fontweight='bold')
ax2.set_ylabel('Normalized Latency (2×2 = 1.0)', fontsize=13, fontweight='bold')
ax2.set_title('Latency Scaling Factor', fontsize=14, fontweight='bold')
ax2.set_xticks(mesh_labels)
ax2.set_xticklabels(['2×2', '3×3', '4×4'], fontsize=11)
ax2.grid(True, alpha=0.3, linestyle='--')
ax2.legend(loc='upper left', fontsize=11)
ax2.set_facecolor('#F8F9FA')

# Overall title
fig.suptitle('Network-on-Chip Latency Analysis', fontsize=16, fontweight='bold', y=1.02)

plt.tight_layout()

# Save combined version
plt.savefig('/Users/mahdi/Documents/FPGA-Build/noc_latency_analysis.jpg', 
            dpi=300, bbox_inches='tight', format='jpg')

print("✓ NoC latency analysis chart saved as 'noc_latency_analysis.jpg'")

plt.show()