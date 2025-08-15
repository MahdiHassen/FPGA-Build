#!/usr/bin/env python3
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Data from actual NoC latency measurements
data = {
    '2x2': {
        'packet_latency': {'avg': 16.4087, 'min': 12, 'max': 24.6},
        'network_latency': {'avg': 16.3089, 'min': 12, 'max': 23.2},
        'flit_latency': {'avg': 15.6172, 'min': 12, 'max': 21.2},
        'fragmentation': {'avg': 0.139152, 'min': 0, 'max': 3.25},
        'packet_rate': {'injected': 0.0215742, 'accepted': 0.0215895},
        'flit_rate': {'injected': 0.0511447, 'accepted': 0.0511958},
        'packet_size': 2.37065,
        'hops': 2.55377,
        'runtime': 0.271222
    },
    '3x3': {
        'packet_latency': {'avg': 25.5814, 'min': 17, 'max': 46.15},
        'network_latency': {'avg': 25.4038, 'min': 17, 'max': 43.2},
        'flit_latency': {'avg': 24.6975, 'min': 17, 'max': 36.25},
        'fragmentation': {'avg': 0.403985, 'min': 0, 'max': 8.9},
        'packet_rate': {'injected': 0.00384087, 'accepted': 0.00383413},
        'flit_rate': {'injected': 0.0177123, 'accepted': 0.0177098},
        'packet_size': 4.61152,
        'hops': 3.87156,
        'runtime': 0.532067
    },
    '4x4': {
        'packet_latency': {'avg': 27.8419, 'min': 18, 'max': 65.45},
        'network_latency': {'avg': 27.5251, 'min': 18, 'max': 61.6},
        'flit_latency': {'avg': 19.9778, 'min': 12, 'max': 48.85},
        'fragmentation': {'avg': 1.56302, 'min': 0, 'max': 25.5},
        'packet_rate': {'injected': 0.00277935, 'accepted': 0.00278191},
        'flit_rate': {'injected': 0.0202531, 'accepted': 0.0202709},
        'packet_size': 7.28701,
        'hops': 3.52443,
        'runtime': 0.9414
    }
}

fig = plt.figure(figsize=(20, 12))

# 1. Latency Comparison Bar Chart
ax1 = plt.subplot(2, 3, 1)
sizes = list(data.keys())
packet_lat = [data[s]['packet_latency']['avg'] for s in sizes]
network_lat = [data[s]['network_latency']['avg'] for s in sizes]
flit_lat = [data[s]['flit_latency']['avg'] for s in sizes]

x = np.arange(len(sizes))
width = 0.25

bars1 = ax1.bar(x - width, packet_lat, width, label='Packet Latency', color='#3498db')
bars2 = ax1.bar(x, network_lat, width, label='Network Latency', color='#e74c3c')
bars3 = ax1.bar(x + width, flit_lat, width, label='Flit Latency', color='#2ecc71')

ax1.set_xlabel('Matrix Size', fontsize=12, fontweight='bold')
ax1.set_ylabel('Average Latency (cycles)', fontsize=12, fontweight='bold')
ax1.set_title('NoC Average Latency Comparison', fontsize=14, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(sizes)
ax1.legend()
ax1.grid(True, alpha=0.3)

for bars in [bars1, bars2, bars3]:
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{height:.1f}', ha='center', va='bottom', fontsize=9)

# 2. Latency Range (Min-Max) Chart
ax2 = plt.subplot(2, 3, 2)
for i, size in enumerate(sizes):
    packet_range = [data[size]['packet_latency']['min'], data[size]['packet_latency']['max']]
    network_range = [data[size]['network_latency']['min'], data[size]['network_latency']['max']]
    flit_range = [data[size]['flit_latency']['min'], data[size]['flit_latency']['max']]
    
    ax2.plot([i-0.2, i-0.2], packet_range, 'b-', linewidth=3, alpha=0.7)
    ax2.plot(i-0.2, data[size]['packet_latency']['avg'], 'bo', markersize=8)
    
    ax2.plot([i, i], network_range, 'r-', linewidth=3, alpha=0.7)
    ax2.plot(i, data[size]['network_latency']['avg'], 'ro', markersize=8)
    
    ax2.plot([i+0.2, i+0.2], flit_range, 'g-', linewidth=3, alpha=0.7)
    ax2.plot(i+0.2, data[size]['flit_latency']['avg'], 'go', markersize=8)

ax2.set_xlabel('Matrix Size', fontsize=12, fontweight='bold')
ax2.set_ylabel('Latency Range (cycles)', fontsize=12, fontweight='bold')
ax2.set_title('NoC Latency Min-Max Range with Average', fontsize=14, fontweight='bold')
ax2.set_xticks(range(len(sizes)))
ax2.set_xticklabels(sizes)
ax2.legend(['Packet', 'Network', 'Flit'], loc='upper left')
ax2.grid(True, alpha=0.3)

# 3. Throughput Comparison
ax3 = plt.subplot(2, 3, 3)
injected_packet = [data[s]['packet_rate']['injected'] for s in sizes]
accepted_packet = [data[s]['packet_rate']['accepted'] for s in sizes]
injected_flit = [data[s]['flit_rate']['injected'] for s in sizes]
accepted_flit = [data[s]['flit_rate']['accepted'] for s in sizes]

x = np.arange(len(sizes))
width = 0.2

bars1 = ax3.bar(x - 1.5*width, injected_packet, width, label='Injected Packet', color='#3498db', alpha=0.7)
bars2 = ax3.bar(x - 0.5*width, accepted_packet, width, label='Accepted Packet', color='#3498db')
bars3 = ax3.bar(x + 0.5*width, injected_flit, width, label='Injected Flit', color='#e74c3c', alpha=0.7)
bars4 = ax3.bar(x + 1.5*width, accepted_flit, width, label='Accepted Flit', color='#e74c3c')

ax3.set_xlabel('Matrix Size', fontsize=12, fontweight='bold')
ax3.set_ylabel('Rate', fontsize=12, fontweight='bold')
ax3.set_title('NoC Throughput Rates Comparison', fontsize=14, fontweight='bold')
ax3.set_xticks(x)
ax3.set_xticklabels(sizes)
ax3.legend(loc='upper right', fontsize=9)
ax3.grid(True, alpha=0.3)

# 4. Scaling Analysis
ax4 = plt.subplot(2, 3, 4)
metrics = ['Packet\nLatency', 'Network\nLatency', 'Flit\nLatency', 'Fragmentation', 'Packet\nSize', 'Hops', 'Runtime']
normalized_2x2 = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
normalized_3x3 = [
    data['3x3']['packet_latency']['avg'] / data['2x2']['packet_latency']['avg'],
    data['3x3']['network_latency']['avg'] / data['2x2']['network_latency']['avg'],
    data['3x3']['flit_latency']['avg'] / data['2x2']['flit_latency']['avg'],
    data['3x3']['fragmentation']['avg'] / max(data['2x2']['fragmentation']['avg'], 0.001),
    data['3x3']['packet_size'] / data['2x2']['packet_size'],
    data['3x3']['hops'] / data['2x2']['hops'],
    data['3x3']['runtime'] / data['2x2']['runtime']
]
normalized_4x4 = [
    data['4x4']['packet_latency']['avg'] / data['2x2']['packet_latency']['avg'],
    data['4x4']['network_latency']['avg'] / data['2x2']['network_latency']['avg'],
    data['4x4']['flit_latency']['avg'] / data['2x2']['flit_latency']['avg'],
    data['4x4']['fragmentation']['avg'] / max(data['2x2']['fragmentation']['avg'], 0.001),
    data['4x4']['packet_size'] / data['2x2']['packet_size'],
    data['4x4']['hops'] / data['2x2']['hops'],
    data['4x4']['runtime'] / data['2x2']['runtime']
]

x = np.arange(len(metrics))
width = 0.25

bars1 = ax4.bar(x - width, normalized_2x2, width, label='2x2 (baseline)', color='#95a5a6')
bars2 = ax4.bar(x, normalized_3x3, width, label='3x3', color='#f39c12')
bars3 = ax4.bar(x + width, normalized_4x4, width, label='4x4', color='#e74c3c')

ax4.set_xlabel('Metrics', fontsize=12, fontweight='bold')
ax4.set_ylabel('Normalized Value (2x2 = 1.0)', fontsize=12, fontweight='bold')
ax4.set_title('NoC Performance Scaling Analysis', fontsize=14, fontweight='bold')
ax4.set_xticks(x)
ax4.set_xticklabels(metrics, rotation=45, ha='right')
ax4.axhline(y=1, color='black', linestyle='--', alpha=0.3)
ax4.legend()
ax4.grid(True, alpha=0.3)

# 5. Efficiency Metrics
ax5 = plt.subplot(2, 3, 5)
efficiency_data = []
for size in sizes:
    inject_accept_ratio = data[size]['packet_rate']['accepted'] / max(data[size]['packet_rate']['injected'], 0.001)
    efficiency_data.append(inject_accept_ratio)

runtime_data = [data[s]['runtime'] for s in sizes]
packet_sizes = [data[s]['packet_size'] for s in sizes]

ax5_2 = ax5.twinx()

bars = ax5.bar(range(len(sizes)), efficiency_data, alpha=0.6, color='#3498db', label='Inject/Accept Ratio')
line1 = ax5_2.plot(range(len(sizes)), runtime_data, 'r-o', linewidth=2, markersize=8, label='Runtime')
line2 = ax5_2.plot(range(len(sizes)), np.array(packet_sizes)/10, 'g-s', linewidth=2, markersize=8, label='Packet Size/10')

ax5.set_xlabel('Matrix Size', fontsize=12, fontweight='bold')
ax5.set_ylabel('Injection/Acceptance Ratio', fontsize=12, fontweight='bold', color='#3498db')
ax5_2.set_ylabel('Runtime (s) / Packet Size', fontsize=12, fontweight='bold')
ax5.set_title('NoC Efficiency and Runtime Analysis', fontsize=14, fontweight='bold')
ax5.set_xticks(range(len(sizes)))
ax5.set_xticklabels(sizes)
ax5.tick_params(axis='y', labelcolor='#3498db')

# Combine legends
lines1, labels1 = ax5.get_legend_handles_labels()
lines2, labels2 = ax5_2.get_legend_handles_labels()
ax5.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
ax5.grid(True, alpha=0.3)

# 6. Summary Statistics Table
ax6 = plt.subplot(2, 3, 6)
ax6.axis('tight')
ax6.axis('off')

table_data = [
    ['Metric', '2x2', '3x3', '4x4', 'Δ(3x3-2x2)', 'Δ(4x4-3x3)'],
    ['Packet Latency', f"{data['2x2']['packet_latency']['avg']:.1f}", 
     f"{data['3x3']['packet_latency']['avg']:.1f}", 
     f"{data['4x4']['packet_latency']['avg']:.1f}",
     f"+{(data['3x3']['packet_latency']['avg'] - data['2x2']['packet_latency']['avg']):.1f}",
     f"+{(data['4x4']['packet_latency']['avg'] - data['3x3']['packet_latency']['avg']):.1f}"],
    ['Network Latency', f"{data['2x2']['network_latency']['avg']:.1f}", 
     f"{data['3x3']['network_latency']['avg']:.1f}", 
     f"{data['4x4']['network_latency']['avg']:.1f}",
     f"+{(data['3x3']['network_latency']['avg'] - data['2x2']['network_latency']['avg']):.1f}",
     f"+{(data['4x4']['network_latency']['avg'] - data['3x3']['network_latency']['avg']):.1f}"],
    ['Runtime (s)', f"{data['2x2']['runtime']:.3f}", 
     f"{data['3x3']['runtime']:.3f}", 
     f"{data['4x4']['runtime']:.3f}",
     f"+{(data['3x3']['runtime'] - data['2x2']['runtime']):.3f}",
     f"+{(data['4x4']['runtime'] - data['3x3']['runtime']):.3f}"],
    ['Packet Size', f"{data['2x2']['packet_size']:.2f}", 
     f"{data['3x3']['packet_size']:.2f}", 
     f"{data['4x4']['packet_size']:.2f}",
     f"+{(data['3x3']['packet_size'] - data['2x2']['packet_size']):.2f}",
     f"+{(data['4x4']['packet_size'] - data['3x3']['packet_size']):.2f}"],
    ['Avg Hops', f"{data['2x2']['hops']:.2f}", 
     f"{data['3x3']['hops']:.2f}", 
     f"{data['4x4']['hops']:.2f}",
     f"+{(data['3x3']['hops'] - data['2x2']['hops']):.2f}",
     f"-{(data['3x3']['hops'] - data['4x4']['hops']):.2f}"]
]

table = ax6.table(cellText=table_data, loc='center', cellLoc='center')
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1.2, 1.8)

# Style header row
for i in range(6):
    table[(0, i)].set_facecolor('#34495e')
    table[(0, i)].set_text_props(weight='bold', color='white')

# Style data cells
for i in range(1, 6):
    for j in range(1, 4):
        table[(i, j)].set_facecolor('#ecf0f1')
    for j in range(4, 6):
        table[(i, j)].set_facecolor('#e8f8f5')

ax6.set_title('NoC Performance Summary Table', fontsize=14, fontweight='bold', pad=20)

plt.suptitle('Network-on-Chip (NoC) Latency Performance Analysis', fontsize=18, fontweight='bold', y=1.02)
plt.tight_layout()

# Save in both formats
plt.savefig('/Users/mahdi/Documents/FPGA-Build/noc_latency_comparison.png', dpi=300, bbox_inches='tight')
plt.savefig('/Users/mahdi/Documents/FPGA-Build/noc_latency_comparison.jpg', dpi=300, bbox_inches='tight', format='jpg')
plt.show()

print("✓ NoC latency visualizations saved as 'noc_latency_comparison.png' and 'noc_latency_comparison.jpg'")