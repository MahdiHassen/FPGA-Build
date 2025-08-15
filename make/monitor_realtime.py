#!/usr/bin/env python3
"""
Real-time monitor that shows activity even without debug output
"""

import subprocess
import threading
import time
import os
import sys
from datetime import datetime

def run_monitor():
    print("\n" + "="*70)
    print(" "*20 + "FPGA VIDEO STITCHING MONITOR")
    print("="*70)
    
    # Check input files
    left_lines = 0
    right_lines = 0
    if os.path.exists("../res/left.txt"):
        with open("../res/left.txt", 'r') as f:
            left_lines = sum(1 for _ in f)
    if os.path.exists("../res/right.txt"):
        with open("../res/right.txt", 'r') as f:
            right_lines = sum(1 for _ in f)
    
    print(f"\nInput files:")
    print(f"  left.txt:  {left_lines:,} lines")
    print(f"  right.txt: {right_lines:,} lines")
    print("\nExpected output: 1,215,000 lines (450x900x3)")
    print("-"*70 + "\n")
    
    # Clean output
    if os.path.exists("../res/out.txt"):
        os.remove("../res/out.txt")
    
    # Compile
    print("Compiling design...")
    compile_cmd = [
        "iverilog", "-Wall", "-Winfloop",
        "-o", "../outfiles/output.bin",
        "../testbenches/top_tb.v",
        "../design/Controller.v", "../design/image.v", "../design/image2.v",
        "../design/display.v", "../design/RWM_1.v", "../design/RWM_2.v",
        "../design/camera.v", "../design/Grayscaler.v", "../design/filter5x5.v",
        "../design/keypoints.v", "../design/sobel_filter.v", "../design/descriptor.v",
        "../design/matcher.v", "../design/stitcher.v", "../testbenches/top.v"
    ]
    
    result = subprocess.run(compile_cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"❌ Compilation failed")
        return
    print("✅ Compilation successful\n")
    
    # Start simulation
    print("Starting simulation (this takes 10-15 minutes)...")
    print("Output will only appear in the final stage (~90% progress)\n")
    
    start_time = time.time()
    process = subprocess.Popen(
        ["vvp", "../outfiles/output.bin"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    # Monitor in background
    expected_lines = 1215000  # 450*900*3
    last_lines = 0
    last_vcd_size = 0
    spinner = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    spin_idx = 0
    
    print("Stage Progress:")
    print("-"*70)
    
    stages = [
        (0, 10, "📷 Image Loading"),
        (10, 20, "⬜ Grayscale Conversion"),
        (20, 35, "🔍 Gaussian Filtering"),
        (35, 45, "📊 DoG Computation"),
        (45, 60, "📍 Keypoint Detection"),
        (60, 75, "🔑 Descriptor Generation"),
        (75, 85, "🔗 Keypoint Matching"),
        (85, 100, "🖼️  Frame Stitching (output writes here)")
    ]
    
    try:
        while process.poll() is None:
            elapsed = time.time() - start_time
            elapsed_min = elapsed / 60
            
            # Estimate progress based on time (assuming ~10 min total)
            estimated_progress = min(100, (elapsed_min / 10) * 100)
            
            # Get current stage
            current_stage = "Initializing"
            for start, end, name in stages:
                if start <= estimated_progress < end:
                    current_stage = name
                    break
            
            # Check output file
            output_lines = 0
            if os.path.exists("../res/out.txt"):
                try:
                    with open("../res/out.txt", 'r') as f:
                        output_lines = sum(1 for _ in f)
                except:
                    pass
            
            # Check VCD size as activity indicator
            vcd_size = 0
            if os.path.exists("../vcd/interface_tb.vcd"):
                vcd_size = os.path.getsize("../vcd/interface_tb.vcd")
            
            # Determine if simulation is active
            vcd_growing = vcd_size > last_vcd_size
            last_vcd_size = vcd_size
            
            # Build status line
            spinner_char = spinner[spin_idx % len(spinner)]
            spin_idx += 1
            
            if output_lines > 0:
                # Output started!
                progress = (output_lines / expected_lines) * 100
                bar_width = 40
                filled = int(bar_width * output_lines / expected_lines)
                bar = "█" * filled + "░" * (bar_width - filled)
                
                status = f"\r{spinner_char} {current_stage:40} [{bar}] "
                status += f"{progress:5.1f}% | Output: {output_lines:,}/{expected_lines:,} lines"
            else:
                # No output yet
                progress_bar = "░" * 40
                if estimated_progress > 85:
                    status = f"\r{spinner_char} {current_stage:40} [{progress_bar}] Starting output phase..."
                else:
                    status = f"\r{spinner_char} {current_stage:40} [{progress_bar}] Processing (no output yet - normal)"
            
            status += f" | Time: {elapsed:.0f}s"
            
            if vcd_growing:
                status += " ✓"
            
            sys.stdout.write(status + "  ")
            sys.stdout.flush()
            
            # If output changed, note it
            if output_lines != last_lines and output_lines > 0:
                print(f"\n🎉 Output started! Writing {output_lines:,} lines...")
                last_lines = output_lines
            
            time.sleep(0.5)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        process.terminate()
        return
    
    # Get final line count
    final_lines = 0
    if os.path.exists("../res/out.txt"):
        with open("../res/out.txt", 'r') as f:
            final_lines = sum(1 for _ in f)
    
    print("\n\n" + "="*70)
    if final_lines >= expected_lines:
        print(" "*25 + "✅ SUCCESS!")
        print("="*70)
        print(f"\nOutput generated: {final_lines:,} lines")
        print("\nNow run: python3 ../res/hexToImage.py")
        print("Output will be saved as STITCH1.jpg")
    else:
        print(" "*20 + "⚠️  SIMULATION ENDED")
        print("="*70)
        print(f"\nOutput lines: {final_lines:,} (expected {expected_lines:,})")
        if final_lines == 0:
            print("\nNo output generated - simulation may need more time")
        else:
            print("\nPartial output generated")

if __name__ == "__main__":
    run_monitor()