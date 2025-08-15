#!/usr/bin/env python3
"""
Pipeline-aware monitor for FPGA Video Stitching
Shows which stage is currently processing
"""

import subprocess
import time
import os
import sys
from datetime import datetime

class PipelineMonitor:
    def __init__(self):
        self.start_time = None
        self.output_file = "../res/out.txt"
        self.total_cycles = 5430025  # From testbench
        
        # Pipeline stages with approximate cycle ranges
        self.stages = [
            {"name": "Image Loading", "start": 0, "end": 18, "emoji": "📷"},
            {"name": "Grayscale Conversion", "start": 18, "end": 27, "emoji": "⬜"},
            {"name": "Gaussian Filtering", "start": 27, "end": 40, "emoji": "🔍"},
            {"name": "DoG Computation", "start": 40, "end": 50, "emoji": "📊"},
            {"name": "Keypoint Detection", "start": 50, "end": 65, "emoji": "📍"},
            {"name": "Descriptor Generation", "start": 65, "end": 80, "emoji": "🔑"},
            {"name": "Keypoint Matching", "start": 80, "end": 90, "emoji": "🔗"},
            {"name": "Frame Stitching", "start": 90, "end": 100, "emoji": "🖼️"},
        ]
        
    def get_current_stage(self, progress):
        """Determine which pipeline stage is active"""
        for stage in self.stages:
            if stage["start"] <= progress < stage["end"]:
                return stage
        return self.stages[-1]
    
    def draw_progress_bar(self, progress, width=50):
        """Create a visual progress bar"""
        filled = int(width * progress / 100)
        bar = "█" * filled + "░" * (width - filled)
        return f"[{bar}]"
    
    def format_time(self, seconds):
        """Format seconds into readable time"""
        mins, secs = divmod(int(seconds), 60)
        if mins > 0:
            return f"{mins}m {secs}s"
        return f"{secs}s"
    
    def run_simulation(self):
        """Run simulation with pipeline-aware monitoring"""
        print("\n" + "="*70)
        print(" "*20 + "FPGA VIDEO STITCHING PIPELINE")
        print("="*70)
        print("\nPipeline Stages:")
        for i, stage in enumerate(self.stages, 1):
            print(f"  {i}. {stage['emoji']} {stage['name']:25} ({stage['start']}-{stage['end']}%)")
        print("\n" + "="*70 + "\n")
        
        # Clean output
        if os.path.exists(self.output_file):
            os.remove(self.output_file)
        
        # Compile
        print("Compiling design...")
        compile_cmd = [
            "iverilog", "-Wall", "-Winfloop",
            "-o", "../outfiles/output.bin",
            "../testbenches/top_tb_debug.v",
            "../design/Controller.v", "../design/image.v", "../design/image2.v",
            "../design/display.v", "../design/RWM_1.v", "../design/RWM_2.v",
            "../design/camera.v", "../design/Grayscaler.v", "../design/filter5x5.v",
            "../design/keypoints.v", "../design/sobel_filter.v", "../design/descriptor.v",
            "../design/matcher.v", "../design/stitcher.v", "../testbenches/top.v"
        ]
        
        result = subprocess.run(compile_cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ Compilation failed:\n{result.stderr}")
            return False
        print("✅ Compilation successful\n")
        
        # Run simulation
        print("Starting simulation...\n")
        self.start_time = time.time()
        
        process = subprocess.Popen(
            ["vvp", "../outfiles/output.bin"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        
        last_stage = None
        
        try:
            # Read output line by line
            for line in iter(process.stdout.readline, ''):
                if not line:
                    break
                    
                # Parse progress from debug output
                if "[Progress]" in line:
                    try:
                        # Extract cycle count
                        parts = line.split("Cycle:")
                        if len(parts) > 1:
                            cycle_str = parts[1].split("|")[0].strip()
                            cycles = int(cycle_str)
                            progress = (cycles / self.total_cycles) * 100
                            
                            # Get current stage
                            stage = self.get_current_stage(progress)
                            
                            # Print stage change
                            if stage != last_stage:
                                print(f"\n{'='*70}")
                                print(f" {stage['emoji']} Entering Stage: {stage['name']}")
                                print(f"{'='*70}\n")
                                last_stage = stage
                            
                            # Update progress display
                            elapsed = time.time() - self.start_time
                            bar = self.draw_progress_bar(progress)
                            
                            # Check output file
                            lines = 0
                            if os.path.exists(self.output_file):
                                try:
                                    with open(self.output_file, 'r') as f:
                                        lines = sum(1 for _ in f)
                                except:
                                    pass
                            
                            # Build status line
                            status = f"\r{stage['emoji']} {stage['name']:25} "
                            status += f"{bar} {progress:5.1f}% "
                            status += f"Time: {self.format_time(elapsed):8} "
                            
                            if stage['name'] == "Frame Stitching":
                                status += f"Output: {lines:,} lines"
                            elif lines > 0:
                                status += f"(Output started: {lines:,} lines)"
                            else:
                                status += "(No output yet - normal until stitching)"
                            
                            sys.stdout.write(status)
                            sys.stdout.flush()
                    except Exception as e:
                        pass
                
                # Print milestones
                if "[MILESTONE]" in line:
                    print(f"\n  {line.strip()}")
                    
            # Wait for completion
            process.wait()
            
            print("\n\n" + "="*70)
            print(" "*25 + "SIMULATION COMPLETE!")
            print("="*70)
            
            # Check output
            if os.path.exists(self.output_file):
                with open(self.output_file, 'r') as f:
                    lines = sum(1 for _ in f)
                print(f"\n✅ Output file generated: {lines:,} lines")
                if lines == 607500:
                    print("✅ Output complete! Run: python3 ../res/hexToImage.py")
                else:
                    print(f"⚠️  Output incomplete: {lines:,}/607,500 lines")
            else:
                print("\n❌ No output file generated")
                
        except KeyboardInterrupt:
            print("\n\n⚠️  Simulation interrupted")
            process.terminate()
            return False
            
        return True

def main():
    monitor = PipelineMonitor()
    monitor.run_simulation()

if __name__ == "__main__":
    main()