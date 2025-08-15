#!/usr/bin/env python3
"""
Analyze and visualize pipeline metrics from simulation
"""

import os
import re
import sys
from collections import OrderedDict

def parse_metrics_file(filepath):
    """Parse the metrics file and extract all timing information"""
    
    if not os.path.exists(filepath):
        print(f"❌ Metrics file not found: {filepath}")
        print("Run the simulation with metrics testbench first:")
        print("  python3 monitor_metrics.py")
        return None
    
    metrics = OrderedDict()
    
    with open(filepath, 'r') as f:
        lines = f.readlines()
    
    # Parse stage timings
    current_stage = None
    for i, line in enumerate(lines):
        # Stage headers
        if "Image Loading:" in line:
            current_stage = "Image Loading"
            metrics[current_stage] = {}
        elif "Grayscale Conversion:" in line:
            current_stage = "Grayscale Conversion"
            metrics[current_stage] = {}
        elif "Gaussian Filtering:" in line:
            current_stage = "Gaussian Filtering"
            metrics[current_stage] = {}
        elif "Keypoint Detection:" in line:
            current_stage = "Keypoint Detection"
            metrics[current_stage] = {}
        elif "Descriptor Generation:" in line:
            current_stage = "Descriptor Generation"
            metrics[current_stage] = {}
        elif "Keypoint Matching:" in line:
            current_stage = "Keypoint Matching"
            metrics[current_stage] = {}
        elif "Frame Stitching:" in line:
            current_stage = "Frame Stitching"
            metrics[current_stage] = {}
        
        # Parse values for current stage
        if current_stage and current_stage in metrics:
            if "Start Cycle:" in line:
                cycle = int(re.search(r'Start Cycle:\s*(\d+)', line).group(1))
                metrics[current_stage]['start_cycle'] = cycle
            elif "Cycles from" in line:
                cycles = int(re.search(r':\s*(\d+)', line).group(1))
                metrics[current_stage]['stage_cycles'] = cycles
            elif "Latency:" in line and "ms" in line:
                latency = float(re.search(r'Latency:\s*([\d.]+)\s*ms', line).group(1))
                metrics[current_stage]['latency_ms'] = latency
            elif "Time:" in line and "ms" in line and current_stage == "Image Loading":
                time_ms = float(re.search(r'Time:\s*([\d.]+)\s*ms', line).group(1))
                metrics[current_stage]['time_ms'] = time_ms
        
        # Overall metrics
        if "First Input to First Output Latency:" in line:
            metrics['First-to-First'] = {}
            # Get next lines
            if i+1 < len(lines) and "Cycles:" in lines[i+1]:
                cycles = int(re.search(r'Cycles:\s*(\d+)', lines[i+1]).group(1))
                metrics['First-to-First']['cycles'] = cycles
            if i+2 < len(lines) and "Time:" in lines[i+2]:
                time_ms = float(re.search(r'Time:\s*([\d.]+)\s*ms', lines[i+2]).group(1))
                metrics['First-to-First']['time_ms'] = time_ms
        
        if "Total End-to-End Latency:" in line:
            metrics['End-to-End'] = {}
            if i+1 < len(lines) and "Cycles:" in lines[i+1]:
                cycles = int(re.search(r'Cycles:\s*(\d+)', lines[i+1]).group(1))
                metrics['End-to-End']['cycles'] = cycles
            if i+2 < len(lines) and "Time:" in lines[i+2]:
                time_ms = float(re.search(r'Time:\s*([\d.]+)\s*ms', lines[i+2]).group(1))
                metrics['End-to-End']['time_ms'] = time_ms
        
        # Output statistics
        if "Total outputs generated:" in line:
            outputs = int(re.search(r':\s*(\d+)', line).group(1))
            metrics['Outputs'] = {'count': outputs}
        
        if "Output Generation Rate:" in line:
            if 'Output Rate' not in metrics:
                metrics['Output Rate'] = {}
            # Get rate from next lines
            if i+2 < len(lines) and "Rate:" in lines[i+2]:
                rate = float(re.search(r'Rate:\s*([\d.]+)', lines[i+2]).group(1))
                metrics['Output Rate']['rate'] = rate
    
    return metrics

def print_pipeline_diagram(metrics):
    """Print a visual pipeline diagram with timing"""
    
    print("\n" + "="*80)
    print(" "*25 + "PIPELINE TIMING DIAGRAM")
    print("="*80)
    
    # Calculate total cycles
    total_cycles = 0
    if 'End-to-End' in metrics and 'cycles' in metrics['End-to-End']:
        total_cycles = metrics['End-to-End']['cycles']
    
    if total_cycles == 0:
        print("No timing data available")
        return
    
    # Print timeline header
    print("\nCycle Timeline (each '=' represents ~50,000 cycles):")
    print("0" + " "*38 + f"{total_cycles//2:,}" + " "*35 + f"{total_cycles:,}")
    print("|" + "="*78 + "|")
    
    # Print each stage as a bar
    stages = [
        'Image Loading', 'Grayscale Conversion', 'Gaussian Filtering',
        'Keypoint Detection', 'Descriptor Generation', 'Keypoint Matching',
        'Frame Stitching'
    ]
    
    for stage in stages:
        if stage in metrics and 'start_cycle' in metrics[stage]:
            start = metrics[stage]['start_cycle']
            # Calculate position on 80-char line
            pos = int((start / total_cycles) * 78) if total_cycles > 0 else 0
            
            # Print stage bar
            bar = " " * pos + "▶"
            if 'stage_cycles' in metrics[stage]:
                duration = metrics[stage]['stage_cycles']
                bar_len = max(1, int((duration / total_cycles) * 78))
                bar += "━" * min(bar_len, 78 - pos)
            
            # Add stage name and timing
            stage_name = stage[:20].ljust(20)
            if 'latency_ms' in metrics[stage]:
                timing = f"{metrics[stage]['latency_ms']:.2f} ms"
            else:
                timing = f"{start:,} cy"
            
            print(f"{stage_name} {bar[:58]} {timing:>10}")
    
    print("|" + "="*78 + "|")

def print_performance_summary(metrics):
    """Print performance summary table"""
    
    print("\n" + "="*80)
    print(" "*25 + "PERFORMANCE SUMMARY")
    print("="*80)
    
    # Assume 100MHz clock
    clock_freq = 100_000_000
    clock_period_ns = 10  # 10ns for 100MHz
    
    print(f"\nAssumed Clock: 100 MHz (10 ns period)")
    print("-"*80)
    
    # Stage-by-stage breakdown
    print(f"\n{'Pipeline Stage':<25} | {'Cycles':>12} | {'Time (ms)':>10} | {'Throughput':>15}")
    print("-"*80)
    
    stages = [
        'Image Loading', 'Grayscale Conversion', 'Gaussian Filtering',
        'Keypoint Detection', 'Descriptor Generation', 'Keypoint Matching',
        'Frame Stitching'
    ]
    
    total_pixels = 450 * 450 * 2  # Two images
    
    for stage in stages:
        if stage in metrics:
            cycles = metrics[stage].get('stage_cycles', 0)
            latency_ms = metrics[stage].get('latency_ms', 0)
            
            # Calculate throughput
            if cycles > 0:
                if stage == 'Frame Stitching':
                    pixels = 450 * 900  # Output size
                else:
                    pixels = total_pixels
                throughput = pixels / cycles
                throughput_str = f"{throughput:.2f} px/cy"
            else:
                throughput_str = "-"
            
            print(f"{stage:<25} | {cycles:>12,} | {latency_ms:>10.3f} | {throughput_str:>15}")
    
    print("-"*80)
    
    # Overall metrics
    if 'First-to-First' in metrics:
        print(f"\n{'First Input → First Output':<25}: {metrics['First-to-First']['cycles']:>12,} cycles "
              f"({metrics['First-to-First']['time_ms']:>8.3f} ms)")
    
    if 'End-to-End' in metrics:
        print(f"{'Total Pipeline Latency':<25}: {metrics['End-to-End']['cycles']:>12,} cycles "
              f"({metrics['End-to-End']['time_ms']:>8.3f} ms)")
    
    if 'Output Rate' in metrics and 'rate' in metrics['Output Rate']:
        rate = metrics['Output Rate']['rate']
        print(f"{'Output Generation Rate':<25}: {rate:>12.2f} outputs/cycle")
        
        # Calculate effective frame rate
        if 'End-to-End' in metrics:
            total_time_s = metrics['End-to-End']['time_ms'] / 1000
            fps = 1.0 / total_time_s if total_time_s > 0 else 0
            print(f"{'Effective Frame Rate':<25}: {fps:>12.2f} fps @ 100MHz")
    
    print("="*80)

def print_optimization_suggestions(metrics):
    """Analyze metrics and suggest optimizations"""
    
    print("\n" + "="*80)
    print(" "*25 + "OPTIMIZATION ANALYSIS")
    print("="*80)
    
    # Find bottlenecks
    stages = [
        'Image Loading', 'Grayscale Conversion', 'Gaussian Filtering',
        'Keypoint Detection', 'Descriptor Generation', 'Keypoint Matching',
        'Frame Stitching'
    ]
    
    # Find longest stage
    max_cycles = 0
    bottleneck = None
    for stage in stages:
        if stage in metrics and 'stage_cycles' in metrics[stage]:
            cycles = metrics[stage]['stage_cycles']
            if cycles > max_cycles:
                max_cycles = cycles
                bottleneck = stage
    
    if bottleneck:
        print(f"\n🔍 Bottleneck Analysis:")
        print(f"   Slowest stage: {bottleneck}")
        print(f"   Takes {max_cycles:,} cycles ({metrics[bottleneck].get('latency_ms', 0):.2f} ms)")
        
        # Calculate potential speedup
        if 'End-to-End' in metrics:
            total = metrics['End-to-End']['cycles']
            percent = (max_cycles / total) * 100 if total > 0 else 0
            print(f"   Represents {percent:.1f}% of total pipeline time")
    
    print(f"\n💡 Optimization Suggestions:")
    
    suggestions = []
    
    # Check each stage for optimization opportunities
    if 'Gaussian Filtering' in metrics and metrics['Gaussian Filtering'].get('stage_cycles', 0) > 500000:
        suggestions.append("• Gaussian Filtering is slow - consider separable filters or approximations")
    
    if 'Keypoint Detection' in metrics and metrics['Keypoint Detection'].get('stage_cycles', 0) > 800000:
        suggestions.append("• Keypoint Detection is slow - consider parallel detection or reduced octaves")
    
    if 'Descriptor Generation' in metrics and metrics['Descriptor Generation'].get('stage_cycles', 0) > 800000:
        suggestions.append("• Descriptor Generation is slow - consider BRIEF or ORB descriptors instead")
    
    if 'First-to-First' in metrics and metrics['First-to-First'].get('cycles', 0) > 4000000:
        suggestions.append("• High latency - consider pipelining stages for concurrent processing")
    
    if 'Output Rate' in metrics and metrics['Output Rate'].get('rate', 0) < 1.0:
        suggestions.append("• Low output rate - consider parallel stitching or tile-based processing")
    
    if not suggestions:
        suggestions.append("• Pipeline is reasonably balanced")
        suggestions.append("• Consider parallel processing for multiple image pairs")
    
    for suggestion in suggestions:
        print(suggestion)
    
    print("\n📊 Resource Usage Estimates (for FPGA implementation):")
    print("   • Block RAM: ~4-5 MB for image storage")
    print("   • DSP Slices: ~100-200 for convolutions and arithmetic")
    print("   • LUTs: ~50,000-100,000 for control and datapath")
    print("   • Target Clock: 100-200 MHz achievable on modern FPGAs")
    
    print("="*80)

def main():
    """Main analysis function"""
    
    print("\n" + "="*80)
    print(" "*20 + "FPGA PIPELINE METRICS ANALYZER")
    print("="*80)
    
    metrics_file = "../res/pipeline_metrics.txt"
    
    # Parse metrics
    metrics = parse_metrics_file(metrics_file)
    
    if not metrics:
        print("\n❌ No metrics data available")
        print("\nTo generate metrics:")
        print("  1. cd /Users/mahdi/Documents/FPGA-Build/make")
        print("  2. python3 monitor_metrics.py")
        return
    
    # Print analysis
    print_pipeline_diagram(metrics)
    print_performance_summary(metrics)
    print_optimization_suggestions(metrics)
    
    print(f"\n📄 Raw metrics file: {metrics_file}")
    print("="*80)

if __name__ == "__main__":
    main()