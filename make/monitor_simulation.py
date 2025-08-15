#!/usr/bin/env python3
"""
Real-time simulation monitor for FPGA Video Stitching
Tracks progress, metrics, and provides live updates
"""

import subprocess
import threading
import time
import os
import sys
from datetime import datetime
import signal

class SimulationMonitor:
    def __init__(self):
        self.start_time = None
        self.output_file = "../res/out.txt"
        self.vcd_file = "../vcd/interface_tb.vcd"
        self.metrics = {
            'lines_written': 0,
            'vcd_size': 0,
            'elapsed_time': 0,
            'estimated_progress': 0
        }
        self.process = None
        self.monitoring = True
        
        # Expected output size (450x450 pixels * 3 channels)
        self.expected_lines = 450 * 450 * 3  # 607,500 lines
        
    def format_time(self, seconds):
        """Format seconds into readable time"""
        mins, secs = divmod(int(seconds), 60)
        hours, mins = divmod(mins, 60)
        if hours > 0:
            return f"{hours}h {mins}m {secs}s"
        elif mins > 0:
            return f"{mins}m {secs}s"
        else:
            return f"{secs}s"
    
    def format_size(self, bytes):
        """Format bytes into readable size"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes < 1024.0:
                return f"{bytes:.1f} {unit}"
            bytes /= 1024.0
        return f"{bytes:.1f} TB"
    
    def get_file_lines(self, filepath):
        """Count lines in a file"""
        try:
            with open(filepath, 'r') as f:
                return sum(1 for _ in f)
        except:
            return 0
    
    def get_file_size(self, filepath):
        """Get file size in bytes"""
        try:
            return os.path.getsize(filepath)
        except:
            return 0
    
    def monitor_progress(self):
        """Monitor simulation progress in real-time"""
        print("\n" + "="*60)
        print("FPGA VIDEO STITCHING SIMULATION MONITOR")
        print("="*60)
        print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Expected Output: {self.expected_lines:,} lines")
        print("-"*60)
        
        last_lines = 0
        last_update = time.time()
        
        while self.monitoring:
            current_time = time.time()
            self.metrics['elapsed_time'] = current_time - self.start_time
            
            # Check output file progress
            current_lines = self.get_file_lines(self.output_file)
            self.metrics['lines_written'] = current_lines
            
            # Check VCD file size
            self.metrics['vcd_size'] = self.get_file_size(self.vcd_file)
            
            # Calculate progress percentage
            if self.expected_lines > 0:
                self.metrics['estimated_progress'] = (current_lines / self.expected_lines) * 100
            
            # Calculate processing rate
            time_diff = current_time - last_update
            if time_diff > 0:
                lines_per_sec = (current_lines - last_lines) / time_diff
            else:
                lines_per_sec = 0
            
            # Estimate time remaining
            if lines_per_sec > 0 and current_lines < self.expected_lines:
                remaining_lines = self.expected_lines - current_lines
                eta_seconds = remaining_lines / lines_per_sec
                eta_str = self.format_time(eta_seconds)
            else:
                eta_str = "Calculating..."
            
            # Print status update
            sys.stdout.write('\r' + ' '*80 + '\r')  # Clear line
            
            status = (f"Progress: {self.metrics['estimated_progress']:.1f}% | "
                     f"Lines: {current_lines:,}/{self.expected_lines:,} | "
                     f"Rate: {lines_per_sec:.0f} lines/s | "
                     f"Time: {self.format_time(self.metrics['elapsed_time'])} | "
                     f"ETA: {eta_str}")
            
            sys.stdout.write(status)
            sys.stdout.flush()
            
            # Update for next iteration
            last_lines = current_lines
            last_update = current_time
            
            # Check if simulation is complete
            if current_lines >= self.expected_lines:
                print("\n\n✅ SIMULATION COMPLETE!")
                self.monitoring = False
                break
            
            # Check if process is still running
            if self.process and self.process.poll() is not None:
                if current_lines < self.expected_lines:
                    print("\n\n⚠️  Simulation ended early")
                self.monitoring = False
                break
            
            time.sleep(1)  # Update every second
    
    def print_stage_info(self):
        """Print information about simulation stages"""
        print("\nSIMULATION STAGES:")
        print("-"*40)
        stages = [
            ("1. Image Loading", "Loading left.jpg and right.jpg"),
            ("2. Grayscale Conversion", "Converting RGB to grayscale"),
            ("3. Gaussian Filtering", "Applying 4 different sigma values"),
            ("4. DoG Computation", "Computing Difference of Gaussian"),
            ("5. Keypoint Detection", "Finding local maxima/minima"),
            ("6. Descriptor Generation", "Creating SIFT descriptors"),
            ("7. Keypoint Matching", "Matching features between images"),
            ("8. Frame Stitching", "Blending overlapped regions"),
            ("9. Output Generation", "Writing stitched result")
        ]
        for stage, desc in stages:
            print(f"  {stage}: {desc}")
        print("-"*40 + "\n")
    
    def print_final_metrics(self):
        """Print final simulation metrics"""
        print("\n" + "="*60)
        print("SIMULATION METRICS")
        print("="*60)
        print(f"Total Time: {self.format_time(self.metrics['elapsed_time'])}")
        print(f"Output Lines: {self.metrics['lines_written']:,}")
        print(f"VCD Size: {self.format_size(self.metrics['vcd_size'])}")
        print(f"Completion: {self.metrics['estimated_progress']:.1f}%")
        
        if self.metrics['elapsed_time'] > 0:
            avg_rate = self.metrics['lines_written'] / self.metrics['elapsed_time']
            print(f"Average Rate: {avg_rate:.0f} lines/second")
        
        print("="*60)
    
    def run_simulation(self):
        """Run the Verilog simulation with monitoring"""
        self.print_stage_info()
        
        # Clean previous output
        if os.path.exists(self.output_file):
            os.remove(self.output_file)
        
        print("Starting simulation compilation...")
        
        # Compile
        compile_cmd = [
            "iverilog", "-Wall", "-Winfloop", 
            "-o", "../outfiles/output.bin",
            "../testbenches/top_tb.v",
            "../design/Controller.v",
            "../design/image.v",
            "../design/image2.v", 
            "../design/display.v",
            "../design/RWM_1.v",
            "../design/RWM_2.v",
            "../design/camera.v",
            "../design/Grayscaler.v",
            "../design/filter5x5.v",
            "../design/keypoints.v",
            "../design/sobel_filter.v",
            "../design/descriptor.v",
            "../design/matcher.v",
            "../design/stitcher.v",
            "../testbenches/top.v"
        ]
        
        result = subprocess.run(compile_cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ Compilation failed:\n{result.stderr}")
            return False
        
        print("✅ Compilation successful")
        print("\nStarting simulation execution...")
        print("(This will take 5-10 minutes)\n")
        
        # Start simulation
        self.start_time = time.time()
        self.process = subprocess.Popen(
            ["vvp", "../outfiles/output.bin"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Start monitoring thread
        monitor_thread = threading.Thread(target=self.monitor_progress)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        # Wait for process to complete
        try:
            stdout, stderr = self.process.communicate()
            if stderr:
                print(f"\nWarnings/Errors:\n{stderr}")
        except KeyboardInterrupt:
            print("\n\n⚠️  Simulation interrupted by user")
            self.process.terminate()
            self.monitoring = False
            return False
        
        # Wait for monitor thread to finish
        self.monitoring = False
        monitor_thread.join()
        
        self.print_final_metrics()
        return True

def main():
    monitor = SimulationMonitor()
    
    # Handle Ctrl+C gracefully
    def signal_handler(sig, frame):
        print("\n\nStopping simulation...")
        monitor.monitoring = False
        if monitor.process:
            monitor.process.terminate()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    success = monitor.run_simulation()
    
    if success and monitor.metrics['lines_written'] >= monitor.expected_lines:
        print("\n✅ Simulation completed successfully!")
        print("You can now run: python3 ../res/hexToImage.py")
        print("to generate the stitched output image (OUT.jpg)")
    else:
        print("\n⚠️  Simulation may not have completed fully")
        print(f"Only {monitor.metrics['lines_written']:,} lines written out of {monitor.expected_lines:,} expected")

if __name__ == "__main__":
    main()