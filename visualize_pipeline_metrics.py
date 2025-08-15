#!/usr/bin/env python3
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from matplotlib.patches import Rectangle
import seaborn as sns

plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

data = {
    'stages': [
        'Image Loading',
        'Grayscale Conversion', 
        'Gaussian Filtering',
        'Keypoint Detection',
        'Descriptor Generation',
        'Frame Stitching'
    ],
    'start_cycles': [3, 607506, 1620007, 2026060, 2426472, 2542761],
    'end_cycles': [607504, 1417503, 1820008, 2426412, 2428072, 4972759],
    'durations': [607501, 809997, 200001, 400352, 1600, 2429998],
    'active_cycles': [607501, 202500, 202500, 300, 256, 1215000],
    'time_ms': [6.075, 8.100, 2.000, 4.004, 0.016, 24.300],
    'efficiency': [100.0, 25.0, 101.2, 0.1, 16.0, 50.0]
}

colors = plt.cm.Set3(np.linspace(0, 1, len(data['stages'])))

fig = plt.figure(figsize=(20, 14))

ax1 = plt.subplot(2, 3, 1)
bars = ax1.bar(range(len(data['stages'])), data['time_ms'], color=colors)
ax1.set_xlabel('Pipeline Stage', fontsize=12, fontweight='bold')
ax1.set_ylabel('Processing Time (ms)', fontsize=12, fontweight='bold')
ax1.set_title('Processing Time by Pipeline Stage', fontsize=14, fontweight='bold')
ax1.set_xticks(range(len(data['stages'])))
ax1.set_xticklabels(data['stages'], rotation=45, ha='right')
ax1.grid(True, alpha=0.3)

for i, (bar, val) in enumerate(zip(bars, data['time_ms'])):
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 0.5,
             f'{val:.2f}ms', ha='center', va='bottom', fontsize=10)

ax2 = plt.subplot(2, 3, 2)
efficiency_colors = ['#2ecc71' if e >= 50 else '#e74c3c' if e < 25 else '#f39c12' 
                    for e in data['efficiency']]
bars2 = ax2.bar(range(len(data['stages'])), data['efficiency'], color=efficiency_colors)
ax2.set_xlabel('Pipeline Stage', fontsize=12, fontweight='bold')
ax2.set_ylabel('Efficiency (%)', fontsize=12, fontweight='bold')
ax2.set_title('Processing Efficiency by Stage', fontsize=14, fontweight='bold')
ax2.set_xticks(range(len(data['stages'])))
ax2.set_xticklabels(data['stages'], rotation=45, ha='right')
ax2.axhline(y=50, color='green', linestyle='--', alpha=0.5, label='50% threshold')
ax2.axhline(y=100, color='blue', linestyle='--', alpha=0.5, label='100% optimal')
ax2.set_ylim(0, 120)
ax2.legend(loc='upper right')
ax2.grid(True, alpha=0.3)

for i, (bar, val) in enumerate(zip(bars2, data['efficiency'])):
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height + 2,
             f'{val:.1f}%', ha='center', va='bottom', fontsize=10)

ax3 = plt.subplot(2, 3, 3)
sizes = data['durations']
explode = [0.05 if e < 25 else 0 for e in data['efficiency']]
wedges, texts, autotexts = ax3.pie(sizes, labels=data['stages'], autopct='%1.1f%%',
                                    startangle=90, colors=colors, explode=explode)
ax3.set_title('Cycle Distribution Across Stages', fontsize=14, fontweight='bold')
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontweight('bold')
    autotext.set_fontsize(10)

ax4 = plt.subplot(2, 3, 4)
ax4.set_xlim(0, max(data['end_cycles']) * 1.05)
ax4.set_ylim(-0.5, len(data['stages']) - 0.5)

for i, stage in enumerate(data['stages']):
    start = data['start_cycles'][i]
    duration = data['durations'][i]
    active = data['active_cycles'][i]
    
    ax4.barh(i, duration, left=start, height=0.3, 
            color=colors[i], alpha=0.3, label=f'{stage} (idle)')
    
    ax4.barh(i, active, left=start, height=0.3,
            color=colors[i], alpha=0.9)
    
    ax4.text(start + duration/2, i, f'{data["time_ms"][i]:.2f}ms',
            ha='center', va='center', fontsize=9, fontweight='bold')

ax4.set_yticks(range(len(data['stages'])))
ax4.set_yticklabels(data['stages'])
ax4.set_xlabel('Clock Cycles', fontsize=12, fontweight='bold')
ax4.set_title('Pipeline Timeline (Active vs Total Duration)', fontsize=14, fontweight='bold')
ax4.grid(True, alpha=0.3, axis='x')

idle_patch = mpatches.Patch(color='gray', alpha=0.3, label='Idle/Waiting')
active_patch = mpatches.Patch(color='gray', alpha=0.9, label='Active Processing')
ax4.legend(handles=[active_patch, idle_patch], loc='upper right')

ax5 = plt.subplot(2, 3, 5)
x = np.arange(len(data['stages']))
width = 0.35

bars1 = ax5.bar(x - width/2, data['active_cycles'], width, label='Active Cycles', color='#3498db')
bars2 = ax5.bar(x + width/2, np.array(data['durations']) - np.array(data['active_cycles']), 
               width, label='Idle Cycles', color='#e74c3c')

ax5.set_xlabel('Pipeline Stage', fontsize=12, fontweight='bold')
ax5.set_ylabel('Clock Cycles', fontsize=12, fontweight='bold')
ax5.set_title('Active vs Idle Cycles Comparison', fontsize=14, fontweight='bold')
ax5.set_xticks(x)
ax5.set_xticklabels(data['stages'], rotation=45, ha='right')
ax5.legend()
ax5.grid(True, alpha=0.3)

ax6 = plt.subplot(2, 3, 6)
metrics_text = f"""
OVERALL PIPELINE METRICS
{'='*40}

Total Simulation Time: 54.30 ms
Clock Frequency: 100 MHz
Total Cycles: 5,430,026

First Input to Output: 25.43 ms
End-to-End Latency: 49.73 ms

Total Active Cycles: 2,228,058
Overall Efficiency: 41.0%

Output Statistics:
• Total Outputs: 1,215,000
• Completion: 100%
• Throughput: 50.0 Mpixels/s
• Rate: 0.50 outputs/cycle

Top Bottlenecks:
1. Keypoint Detection (0.1% efficiency)
2. Descriptor Gen (16.0% efficiency)
3. Grayscale Conv (25.0% efficiency)
"""

ax6.text(0.05, 0.95, metrics_text, transform=ax6.transAxes,
        fontsize=11, verticalalignment='top', fontfamily='monospace',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
ax6.axis('off')

plt.suptitle('FPGA Video Stitching Pipeline Performance Analysis', 
            fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('/Users/mahdi/Documents/FPGA-Build/pipeline_visualizations.png', dpi=300, bbox_inches='tight')
plt.savefig('/Users/mahdi/Documents/FPGA-Build/pipeline_visualizations.jpg', dpi=300, bbox_inches='tight', format='jpg')
plt.show()

print("✓ Visualizations saved as 'pipeline_visualizations.png' and 'pipeline_visualizations.jpg'")