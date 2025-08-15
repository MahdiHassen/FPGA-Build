#!/usr/bin/env python3
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, ConnectionPatch, Circle
import numpy as np

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 12))

ax1.set_xlim(0, 10)
ax1.set_ylim(0, 8)
ax1.axis('off')
ax1.set_title('FPGA Video Stitching Pipeline Architecture', fontsize=18, fontweight='bold', pad=20)

stages = [
    {'name': 'Image\nLoading', 'x': 1, 'y': 6, 'color': '#3498db', 'cycles': '607.5K', 'eff': '100%'},
    {'name': 'Grayscale\nConversion', 'x': 3, 'y': 6, 'color': '#9b59b6', 'cycles': '810K', 'eff': '25%'},
    {'name': 'Gaussian\nFilter', 'x': 5, 'y': 6, 'color': '#e74c3c', 'cycles': '200K', 'eff': '101%'},
    {'name': 'Keypoint\nDetection', 'x': 7, 'y': 6, 'color': '#f39c12', 'cycles': '400K', 'eff': '0.1%'},
    {'name': 'Descriptor\nGeneration', 'x': 9, 'y': 6, 'color': '#1abc9c', 'cycles': '1.6K', 'eff': '16%'},
    {'name': 'Matching', 'x': 3, 'y': 3, 'color': '#2ecc71', 'cycles': '3', 'eff': 'N/A'},
    {'name': 'Frame\nStitching', 'x': 6, 'y': 3, 'color': '#e67e22', 'cycles': '2.4M', 'eff': '50%'}
]

for i, stage in enumerate(stages[:5]):
    box = FancyBboxPatch((stage['x']-0.6, stage['y']-0.4), 1.2, 0.8,
                         boxstyle="round,pad=0.1", 
                         facecolor=stage['color'], 
                         edgecolor='black',
                         alpha=0.8,
                         linewidth=2)
    ax1.add_patch(box)
    
    ax1.text(stage['x'], stage['y'], stage['name'], 
            ha='center', va='center', fontsize=10, fontweight='bold', color='white')
    
    ax1.text(stage['x'], stage['y']-0.7, f"Cycles: {stage['cycles']}", 
            ha='center', va='center', fontsize=8, style='italic')
    ax1.text(stage['x'], stage['y']-0.9, f"Eff: {stage['eff']}", 
            ha='center', va='center', fontsize=8, style='italic')
    
    if i < 4:
        arrow = patches.FancyArrowPatch((stage['x']+0.6, stage['y']), 
                                       (stages[i+1]['x']-0.6, stages[i+1]['y']),
                                       connectionstyle="arc3", 
                                       arrowstyle='->', 
                                       lw=2, 
                                       color='gray')
        ax1.add_patch(arrow)

for stage in stages[5:]:
    box = FancyBboxPatch((stage['x']-0.6, stage['y']-0.4), 1.2, 0.8,
                         boxstyle="round,pad=0.1", 
                         facecolor=stage['color'], 
                         edgecolor='black',
                         alpha=0.8,
                         linewidth=2)
    ax1.add_patch(box)
    
    ax1.text(stage['x'], stage['y'], stage['name'], 
            ha='center', va='center', fontsize=10, fontweight='bold', color='white')
    
    ax1.text(stage['x'], stage['y']-0.7, f"Cycles: {stage['cycles']}", 
            ha='center', va='center', fontsize=8, style='italic')
    ax1.text(stage['x'], stage['y']-0.9, f"Eff: {stage['eff']}", 
            ha='center', va='center', fontsize=8, style='italic')

arrow1 = patches.FancyArrowPatch((9, 5.6), (3.5, 3.4),
                                connectionstyle="arc3,rad=.3", 
                                arrowstyle='->', 
                                lw=2, 
                                color='gray')
ax1.add_patch(arrow1)

arrow2 = patches.FancyArrowPatch((3.6, 3), (5.4, 3),
                                connectionstyle="arc3", 
                                arrowstyle='->', 
                                lw=2, 
                                color='gray')
ax1.add_patch(arrow2)

ax1.text(0.5, 7, 'Input\nImages', ha='center', va='center', 
        fontsize=10, bbox=dict(boxstyle="round", facecolor='lightgreen'))

ax1.text(9.5, 3, 'Stitched\nOutput', ha='center', va='center', 
        fontsize=10, bbox=dict(boxstyle="round", facecolor='lightcoral'))

arrow_in = patches.FancyArrowPatch((0.8, 6.8), (0.4, 6),
                                  arrowstyle='->', lw=2, color='green')
ax1.add_patch(arrow_in)

arrow_out = patches.FancyArrowPatch((6.6, 3), (9.2, 3),
                                   arrowstyle='->', lw=2, color='red')
ax1.add_patch(arrow_out)

bottleneck = Circle((7, 6), 0.8, fill=False, edgecolor='red', linewidth=3, linestyle='--')
ax1.add_patch(bottleneck)
ax1.text(7, 7.2, 'BOTTLENECK!', ha='center', fontsize=10, color='red', fontweight='bold')

ax2.set_xlim(0, 5500000)
ax2.set_ylim(-1, 7)
ax2.set_xlabel('Clock Cycles', fontsize=12, fontweight='bold')
ax2.set_title('Pipeline Execution Timeline', fontsize=14, fontweight='bold')

timeline_data = [
    {'name': 'Image Loading', 'start': 3, 'end': 607504, 'y': 5, 'color': '#3498db'},
    {'name': 'Grayscale', 'start': 607506, 'end': 1417503, 'y': 4, 'color': '#9b59b6'},
    {'name': 'Filtering', 'start': 1620007, 'end': 1820008, 'y': 3, 'color': '#e74c3c'},
    {'name': 'Keypoint', 'start': 2026060, 'end': 2426412, 'y': 2, 'color': '#f39c12'},
    {'name': 'Descriptor', 'start': 2426472, 'end': 2428072, 'y': 1, 'color': '#1abc9c'},
    {'name': 'Stitching', 'start': 2542761, 'end': 4972759, 'y': 0, 'color': '#e67e22'}
]

for data in timeline_data:
    rect = patches.Rectangle((data['start'], data['y']-0.3), 
                            data['end']-data['start'], 0.6,
                            facecolor=data['color'], 
                            edgecolor='black',
                            alpha=0.8)
    ax2.add_patch(rect)
    
    duration_ms = (data['end'] - data['start']) / 100000
    ax2.text((data['start'] + data['end'])/2, data['y'], 
            f"{data['name']}\n{duration_ms:.2f}ms",
            ha='center', va='center', fontsize=9, color='white', fontweight='bold')

ax2.axvline(x=2542758, color='green', linestyle='--', alpha=0.7, label='First Output (25.4ms)')
ax2.axvline(x=4972756, color='red', linestyle='--', alpha=0.7, label='Pipeline Complete (49.7ms)')

ax2.set_yticks(range(6))
ax2.set_yticklabels(['Stitching', 'Descriptor', 'Keypoint', 'Filtering', 'Grayscale', 'Image Load'])
ax2.grid(True, alpha=0.3, axis='x')
ax2.legend(loc='upper right')

ax2.set_xticks([0, 1000000, 2000000, 3000000, 4000000, 5000000])
ax2.set_xticklabels(['0', '1M', '2M', '3M', '4M', '5M'])

plt.tight_layout()
plt.savefig('/Users/mahdi/Documents/FPGA-Build/pipeline_flow_diagram.png', dpi=300, bbox_inches='tight')
plt.savefig('/Users/mahdi/Documents/FPGA-Build/pipeline_flow_diagram.jpg', dpi=300, bbox_inches='tight', format='jpg')
plt.show()

print("✓ Pipeline flow diagram saved as 'pipeline_flow_diagram.png' and 'pipeline_flow_diagram.jpg'")