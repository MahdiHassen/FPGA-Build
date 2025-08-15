#!/usr/bin/env python3
"""
Clean monitor with proper line clearing for all terminals
"""

import subprocess
import time
import os
import sys
from datetime import datetime

def clear_line():
    """Clear current line properly"""
    sys.stdout.write('\033[2K\033[G')  # ANSI escape: clear line and go to beginning
    sys.stdout.flush()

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
    print("\nExpected output: 1,215,000 lines (450x900x3 panorama)")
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
    print("Starting simulation...")
    print("⚠️  No output will appear until ~90% complete (this is normal)")
    print("    The FPGA processes everything before outputting the stitched result\n")
    
    start_time = time.time()
    process = subprocess.Popen(
        ["vvp", "../outfiles/output.bin"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    # Monitor settings
    expected_lines = 1215000  # 450*900*3
    last_lines = 0
    last_print_time = time.time()
    
    stages = [
        (0, 10, "📷 Image Loading"),
        (10, 20, "⬜ Grayscale Conversion"),
        (20, 35, "🔍 Gaussian Filtering"),
        (35, 45, "📊 DoG Computation"),
        (45, 60, "📍 Keypoint Detection"),
        (60, 75, "🔑 Descriptor Generation"),
        (75, 85, "🔗 Keypoint Matching"),
        (85, 100, "🖼️  Frame Stitching")
    ]
    
    print("Progress:")
    print("-" * 70)
    
    # Reserve space for status line
    print("")  
    
    try:
        while process.poll() is None:
            elapsed = time.time() - start_time
            elapsed_min = elapsed / 60
            
            # Estimate progress (10-15 min total)
            estimated_progress = min(100, (elapsed_min / 12) * 100)
            
            # Get current stage
            current_stage = "Initializing"
            for start, end, name in stages:
                if start <= estimated_progress <= end:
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
            
            # Update every 0.5 seconds
            if time.time() - last_print_time > 0.5:
                clear_line()
                
                # Format time
                mins = int(elapsed / 60)
                secs = int(elapsed % 60)
                time_str = f"{mins:02d}:{secs:02d}"
                
                if output_lines > 0:
                    # Output started!
                    percent = (output_lines / expected_lines) * 100
                    status = f"{current_stage} | {percent:5.1f}% | Lines: {output_lines:,} | Time: {time_str}"
                    
                    if output_lines != last_lines:
                        # New output detected
                        print(f"\n✨ Output started! Writing data...")
                        last_lines = output_lines
                else:
                    # No output yet
                    status = f"{current_stage} | ~{estimated_progress:3.0f}% | Waiting for output | Time: {time_str}"
                
                sys.stdout.write(status)
                sys.stdout.flush()
                last_print_time = time.time()
            
            time.sleep(0.1)
        
    except KeyboardInterrupt:
        clear_line()
        print("\n⚠️  Interrupted by user")
        process.terminate()
        return
    
    clear_line()
    
    # Get final line count
    final_lines = 0
    if os.path.exists("../res/out.txt"):
        with open("../res/out.txt", 'r') as f:
            final_lines = sum(1 for _ in f)
    
    print("\n" + "="*70)
    if final_lines >= expected_lines:
        print(" "*25 + "✅ SUCCESS!")
        print("="*70)
        print(f"\nOutput generated: {final_lines:,} lines")
        print("\nGenerate the stitched image:")
        print("  cd ../res")
        print("  python3 hexToImage.py")
        print("\nOutput will be saved as STITCH1.jpg (450x900 panorama)")
    elif final_lines > 0:
        print(" "*20 + "⚠️  PARTIAL OUTPUT")
        print("="*70)
        print(f"\nOutput lines: {final_lines:,} (expected {expected_lines:,})")
        if final_lines == 607500:
            print("\nGot single image output instead of panorama")
            print("The stitching may not have completed properly")
    else:
        print(" "*20 + "❌ NO OUTPUT")
        print("="*70)
        print("\nNo output was generated.")
        print("The simulation may need more time or there may be an issue.")
    
    elapsed_total = time.time() - start_time
    print(f"\nTotal time: {elapsed_total/60:.1f} minutes")

if __name__ == "__main__":
    run_monitor()