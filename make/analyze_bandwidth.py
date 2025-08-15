#!/usr/bin/env python3
"""
Bandwidth analysis for FPGA Video Stitching Pipeline
Calculates data throughput at each stage
"""

import os
import re
from collections import OrderedDict

def calculate_bandwidth_metrics():
    """Calculate bandwidth for each pipeline stage"""
    
    # System parameters
    CLOCK_FREQ = 100_000_000  # 100 MHz
    CLOCK_PERIOD_NS = 10  # 10 ns
    
    # Data sizes (in bytes)
    INPUT_IMAGE_SIZE = 450 * 450 * 3  # RGB pixels per image
    GRAYSCALE_SIZE = 450 * 450  # Single channel
    FILTER_OUTPUT_SIZE = 450 * 450 * 4  # 4 different sigma values
    DOG_SIZE = 450 * 450 * 3  # 3 DoG levels
    KEYPOINT_SIZE = 1000 * 4  # Estimated ~1000 keypoints, 4 bytes each
    DESCRIPTOR_SIZE = 1000 * 128  # 128-byte SIFT descriptor per keypoint
    OUTPUT_SIZE = 450 * 900 * 3  # Stitched panorama
    
    # Parse metrics file
    metrics_file = "../res/pipeline_metrics.txt"
    if not os.path.exists(metrics_file):
        print("❌ Run 'python3 monitor_metrics.py' first to generate metrics")
        return
    
    with open(metrics_file, 'r') as f:
        content = f.read()
    
    # Extract cycle counts
    stages = OrderedDict()
    
    # Image Loading
    match = re.search(r'Image Loading:.*?Start Cycle:\s*(\d+)', content, re.DOTALL)
    if match:
        stages['Image Loading'] = {
            'start': int(match.group(1)),
            'data_in': INPUT_IMAGE_SIZE * 2,  # Two images
            'data_out': INPUT_IMAGE_SIZE * 2
        }
    
    # Grayscale
    match = re.search(r'Grayscale Conversion:.*?Start Cycle:\s*(\d+).*?Cycles from image load:\s*(\d+)', 
                     content, re.DOTALL)
    if match:
        stages['Grayscale'] = {
            'start': int(match.group(1)),
            'cycles': int(match.group(2)),
            'data_in': INPUT_IMAGE_SIZE * 2,
            'data_out': GRAYSCALE_SIZE * 2
        }
    
    # Filtering
    match = re.search(r'Gaussian Filtering:.*?Start Cycle:\s*(\d+).*?Cycles from grayscale:\s*(\d+)', 
                     content, re.DOTALL)
    if match:
        stages['Filtering'] = {
            'start': int(match.group(1)),
            'cycles': int(match.group(2)),
            'data_in': GRAYSCALE_SIZE * 2,
            'data_out': FILTER_OUTPUT_SIZE * 2
        }
    
    # Keypoint Detection
    match = re.search(r'Keypoint Detection:.*?Start Cycle:\s*(\d+).*?Cycles from filter:\s*(\d+)', 
                     content, re.DOTALL)
    if match:
        stages['Keypoint Detection'] = {
            'start': int(match.group(1)),
            'cycles': int(match.group(2)),
            'data_in': FILTER_OUTPUT_SIZE * 2,
            'data_out': KEYPOINT_SIZE * 2
        }
    
    # Descriptor Generation
    match = re.search(r'Descriptor Generation:.*?Start Cycle:\s*(\d+).*?Cycles from keypoint:\s*(\d+)', 
                     content, re.DOTALL)
    if match:
        stages['Descriptor Gen'] = {
            'start': int(match.group(1)),
            'cycles': int(match.group(2)),
            'data_in': KEYPOINT_SIZE * 2,
            'data_out': DESCRIPTOR_SIZE * 2
        }
    
    # Matching
    match = re.search(r'Keypoint Matching:.*?Start Cycle:\s*(\d+).*?Cycles from descriptor:\s*(\d+)', 
                     content, re.DOTALL)
    if match:
        stages['Matching'] = {
            'start': int(match.group(1)),
            'cycles': int(match.group(2)),
            'data_in': DESCRIPTOR_SIZE * 2,
            'data_out': KEYPOINT_SIZE  # Matched keypoint pairs
        }
    
    # Stitching
    match = re.search(r'Frame Stitching:.*?Start Cycle:\s*(\d+).*?Cycles from matching:\s*(\d+)', 
                     content, re.DOTALL)
    if match:
        # Get output generation cycles
        output_match = re.search(r'Output cycles:\s*(\d+)', content)
        if output_match:
            output_cycles = int(output_match.group(1))
        else:
            output_cycles = 2430000  # Estimate
            
        stages['Stitching'] = {
            'start': int(match.group(1)),
            'cycles': output_cycles,
            'data_in': INPUT_IMAGE_SIZE * 2,  # Original images
            'data_out': OUTPUT_SIZE
        }
    
    # Print bandwidth analysis
    print("\n" + "="*90)
    print(" "*30 + "BANDWIDTH ANALYSIS")
    print("="*90)
    print(f"\nSystem Clock: {CLOCK_FREQ/1e6:.0f} MHz ({CLOCK_PERIOD_NS} ns period)")
    print("-"*90)
    
    print(f"\n{'Stage':<20} | {'Cycles':>10} | {'Data In':>12} | {'Data Out':>12} | {'Bandwidth':>20}")
    print(f"{'':20} | {'':10} | {'(bytes)':>12} | {'(bytes)':>12} | {'In / Out (MB/s)':>20}")
    print("-"*90)
    
    total_data_processed = 0
    
    for stage_name, data in stages.items():
        if 'cycles' not in data or data['cycles'] == 0:
            continue
            
        cycles = data['cycles']
        data_in = data['data_in']
        data_out = data['data_out']
        
        # Calculate time in seconds
        time_s = cycles / CLOCK_FREQ
        
        # Calculate bandwidth in MB/s
        bw_in = (data_in / time_s) / 1_000_000
        bw_out = (data_out / time_s) / 1_000_000
        
        total_data_processed += data_out
        
        print(f"{stage_name:<20} | {cycles:>10,} | {data_in:>12,} | {data_out:>12,} | "
              f"{bw_in:>8.2f} / {bw_out:>8.2f}")
    
    print("-"*90)
    
    # Overall metrics
    match = re.search(r'First Input to First Output Latency:.*?Cycles:\s*(\d+)', content, re.DOTALL)
    if match:
        first_to_first = int(match.group(1))
        time_s = first_to_first / CLOCK_FREQ
        
        # Effective throughput (input to output)
        input_size = INPUT_IMAGE_SIZE * 2
        output_size = OUTPUT_SIZE
        
        input_bw = (input_size / time_s) / 1_000_000
        output_bw = (output_size / time_s) / 1_000_000
        
        print(f"\n{'OVERALL THROUGHPUT':^90}")
        print("-"*90)
        print(f"First-to-First Latency: {first_to_first:,} cycles ({time_s*1000:.2f} ms)")
        print(f"Input Bandwidth:  {input_bw:>8.2f} MB/s ({input_size:,} bytes in {time_s*1000:.2f} ms)")
        print(f"Output Bandwidth: {output_bw:>8.2f} MB/s ({output_size:,} bytes produced)")
        print(f"Data Amplification: {output_size/input_size:.2f}x")
    
    # Memory bandwidth requirements
    print(f"\n{'MEMORY BANDWIDTH REQUIREMENTS':^90}")
    print("-"*90)
    
    # Peak bandwidth (during filtering - heaviest operation)
    if 'Filtering' in stages:
        filter_cycles = stages['Filtering']['cycles']
        filter_time = filter_cycles / CLOCK_FREQ
        
        # Filtering reads grayscale and writes multiple filtered versions
        reads = GRAYSCALE_SIZE * 2  # Read grayscale images
        writes = FILTER_OUTPUT_SIZE * 2  # Write filtered outputs
        
        read_bw = (reads / filter_time) / 1_000_000
        write_bw = (writes / filter_time) / 1_000_000
        total_bw = read_bw + write_bw
        
        print(f"Peak during Gaussian Filtering:")
        print(f"  Read Bandwidth:  {read_bw:>8.2f} MB/s")
        print(f"  Write Bandwidth: {write_bw:>8.2f} MB/s")
        print(f"  Total Required:  {total_bw:>8.2f} MB/s")
        
        # DDR bandwidth comparison
        ddr3_bw = 12800  # DDR3-1600 in MB/s
        ddr4_bw = 25600  # DDR4-3200 in MB/s
        
        print(f"\nMemory Interface Comparison:")
        print(f"  DDR3-1600: {ddr3_bw:,} MB/s ({total_bw/ddr3_bw*100:.1f}% utilized)")
        print(f"  DDR4-3200: {ddr4_bw:,} MB/s ({total_bw/ddr4_bw*100:.1f}% utilized)")
    
    # Data movement analysis
    print(f"\n{'DATA MOVEMENT ANALYSIS':^90}")
    print("-"*90)
    
    print(f"Total Data Processed: {total_data_processed:,} bytes ({total_data_processed/1_000_000:.2f} MB)")
    
    # Calculate data reuse
    if 'Stitching' in stages:
        # Stitching re-reads original images
        data_reuse = INPUT_IMAGE_SIZE * 2
        print(f"Data Reuse: {data_reuse:,} bytes ({data_reuse/1_000_000:.2f} MB)")
        print(f"Reuse Factor: {data_reuse/total_data_processed*100:.1f}%")
    
    # Pixel throughput
    total_pixels_in = 450 * 450 * 2
    total_pixels_out = 450 * 900
    
    if match:
        pixel_rate_in = total_pixels_in / time_s
        pixel_rate_out = total_pixels_out / time_s
        
        print(f"\nPixel Throughput:")
        print(f"  Input:  {pixel_rate_in/1e6:.2f} Mpixels/s")
        print(f"  Output: {pixel_rate_out/1e6:.2f} Mpixels/s")
        
        # Frame rate calculation
        fps = 1.0 / time_s
        print(f"  Effective FPS: {fps:.2f} frames/second @ 100MHz")
    
    # Bus width requirements
    print(f"\n{'BUS WIDTH REQUIREMENTS':^90}")
    print("-"*90)
    
    # Calculate required bus width for real-time operation
    target_fps = 30  # Target 30 FPS
    time_per_frame = 1.0 / target_fps
    
    required_bw = (INPUT_IMAGE_SIZE * 2 + OUTPUT_SIZE) / time_per_frame / 1_000_000
    
    print(f"For 30 FPS real-time operation:")
    print(f"  Required Bandwidth: {required_bw:.2f} MB/s")
    
    # Bus width at different frequencies
    for freq in [100, 200, 300]:
        cycles_available = freq * 1_000_000 * time_per_frame
        bits_per_cycle = (required_bw * 8 * 1_000_000) / (freq * 1_000_000)
        bus_width = int(bits_per_cycle + 0.5)
        
        print(f"  @ {freq} MHz: {bus_width}-bit bus minimum")
    
    print("="*90)

def main():
    calculate_bandwidth_metrics()

if __name__ == "__main__":
    main()