#!/usr/bin/env python3
"""
Enhanced simulation monitor with debugging for FPGA Video Stitching
"""

import subprocess
import threading
import time
import os
import sys
from datetime import datetime
import signal

class SimulationMonitorDebug:
    def __init__(self, debug=True):
        self.debug = debug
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
        self.expected_lines = 450 * 450 * 3  # 607,500 lines
        
    def debug_print(self, msg):
        """Print debug messages"""
        if self.debug:
            print(f"\n[DEBUG {datetime.now().strftime('%H:%M:%S')}] {msg}")
    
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
        except Exception as e:
            if self.debug:
                self.debug_print(f"Error reading {filepath}: {e}")
            return 0
    
    def get_file_size(self, filepath):
        """Get file size in bytes"""
        try:
            return os.path.getsize(filepath)
        except:
            return 0
    
    def check_process_status(self):
        """Check if the simulation process is running properly"""
        if self.process:
            poll = self.process.poll()
            if poll is None:
                return "RUNNING"
            else:
                return f"EXITED (code: {poll})"
        return "NOT STARTED"
    
    def monitor_stdout(self):
        """Monitor stdout from the simulation process"""
        if not self.process:
            return
        
        self.debug_print("Starting stdout monitor thread")
        try:
            for line in iter(self.process.stdout.readline, ''):
                if line:
                    print(f"[SIM OUTPUT] {line.strip()}")
                if not self.monitoring:
                    break
        except Exception as e:
            self.debug_print(f"Stdout monitor error: {e}")
    
    def monitor_stderr(self):
        """Monitor stderr from the simulation process"""
        if not self.process:
            return
            
        self.debug_print("Starting stderr monitor thread")
        try:
            for line in iter(self.process.stderr.readline, ''):
                if line:
                    print(f"[SIM ERROR] {line.strip()}")
                if not self.monitoring:
                    break
        except Exception as e:
            self.debug_print(f"Stderr monitor error: {e}")
    
    def monitor_progress(self):
        """Monitor simulation progress with debug info"""
        print("\n" + "="*60)
        print("FPGA VIDEO STITCHING SIMULATION MONITOR (DEBUG MODE)")
        print("="*60)
        print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Expected Output: {self.expected_lines:,} lines")
        print(f"Output File: {self.output_file}")
        print(f"VCD File: {self.vcd_file}")
        print("-"*60)
        
        last_lines = 0
        last_update = time.time()
        debug_counter = 0
        
        while self.monitoring:
            current_time = time.time()
            self.metrics['elapsed_time'] = current_time - self.start_time
            
            # Debug info every 10 seconds
            debug_counter += 1
            if debug_counter % 10 == 0:
                self.debug_print(f"Process status: {self.check_process_status()}")
                self.debug_print(f"Output file exists: {os.path.exists(self.output_file)}")
                self.debug_print(f"VCD file exists: {os.path.exists(self.vcd_file)}")
                
                # Check for any .vcd files
                vcd_files = []
                if os.path.exists("../vcd"):
                    vcd_files = [f for f in os.listdir("../vcd") if f.endswith('.vcd')]
                self.debug_print(f"VCD files in directory: {vcd_files}")
                
                # Check output directory
                if os.path.exists("../outfiles"):
                    out_files = os.listdir("../outfiles")
                    self.debug_print(f"Files in outfiles: {out_files}")
            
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
            
            # If lines changed, report it
            if current_lines != last_lines:
                self.debug_print(f"Lines increased from {last_lines} to {current_lines}")
            
            # Estimate time remaining
            if lines_per_sec > 0 and current_lines < self.expected_lines:
                remaining_lines = self.expected_lines - current_lines
                eta_seconds = remaining_lines / lines_per_sec
                eta_str = self.format_time(eta_seconds)
            else:
                eta_str = "Calculating..."
            
            # Print status update
            sys.stdout.write('\r' + ' '*100 + '\r')  # Clear line
            
            status = (f"Progress: {self.metrics['estimated_progress']:.1f}% | "
                     f"Lines: {current_lines:,}/{self.expected_lines:,} | "
                     f"Rate: {lines_per_sec:.0f} lines/s | "
                     f"Time: {self.format_time(self.metrics['elapsed_time'])} | "
                     f"VCD: {self.format_size(self.metrics['vcd_size'])}")
            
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
                self.debug_print(f"Process exited with code: {self.process.poll()}")
                if current_lines < self.expected_lines:
                    print("\n\n⚠️  Simulation ended early")
                    # Try to get any remaining output
                    if self.process.stdout:
                        remaining_out = self.process.stdout.read()
                        if remaining_out:
                            print(f"Remaining stdout:\n{remaining_out}")
                    if self.process.stderr:
                        remaining_err = self.process.stderr.read()
                        if remaining_err:
                            print(f"Remaining stderr:\n{remaining_err}")
                self.monitoring = False
                break
            
            time.sleep(1)  # Update every second
    
    def run_simulation(self):
        """Run the Verilog simulation with monitoring"""
        
        # Check if input files exist
        print("\nChecking input files...")
        left_exists = os.path.exists("../res/left.txt")
        right_exists = os.path.exists("../res/right.txt")
        print(f"  left.txt exists: {left_exists}")
        print(f"  right.txt exists: {right_exists}")
        
        if not (left_exists and right_exists):
            print("❌ Input files missing! Please run convert_images.py first")
            return False
        
        # Check file sizes
        if left_exists:
            left_lines = self.get_file_lines("../res/left.txt")
            print(f"  left.txt lines: {left_lines:,}")
        if right_exists:
            right_lines = self.get_file_lines("../res/right.txt")
            print(f"  right.txt lines: {right_lines:,}")
        
        # Clean previous output
        if os.path.exists(self.output_file):
            os.remove(self.output_file)
            print(f"Removed old output file: {self.output_file}")
        
        print("\nStarting simulation compilation...")
        
        # Compile with verbose output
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
        
        print(f"Compile command: {' '.join(compile_cmd)}")
        result = subprocess.run(compile_cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ Compilation failed with code {result.returncode}")
            print(f"STDERR:\n{result.stderr}")
            print(f"STDOUT:\n{result.stdout}")
            return False
        
        print("✅ Compilation successful")
        if result.stderr:
            print(f"Warnings:\n{result.stderr}")
        
        print("\nStarting simulation execution...")
        print("Command: vvp ../outfiles/output.bin")
        
        # Start simulation with unbuffered output
        self.start_time = time.time()
        self.process = subprocess.Popen(
            ["vvp", "../outfiles/output.bin"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,  # Line buffered
            universal_newlines=True
        )
        
        print(f"Process started with PID: {self.process.pid}")
        
        # Start monitoring threads
        stdout_thread = threading.Thread(target=self.monitor_stdout)
        stdout_thread.daemon = True
        stdout_thread.start()
        
        stderr_thread = threading.Thread(target=self.monitor_stderr)
        stderr_thread.daemon = True
        stderr_thread.start()
        
        monitor_thread = threading.Thread(target=self.monitor_progress)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        # Wait for process to complete
        try:
            self.process.wait()
            exit_code = self.process.returncode
            print(f"\nProcess exited with code: {exit_code}")
        except KeyboardInterrupt:
            print("\n\n⚠️  Simulation interrupted by user")
            self.process.terminate()
            self.monitoring = False
            return False
        
        # Wait for monitor thread to finish
        self.monitoring = False
        monitor_thread.join(timeout=2)
        
        return True

def main():
    print("Starting debug monitor...")
    monitor = SimulationMonitorDebug(debug=True)
    
    # Handle Ctrl+C gracefully
    def signal_handler(sig, frame):
        print("\n\nStopping simulation...")
        monitor.monitoring = False
        if monitor.process:
            monitor.process.terminate()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    success = monitor.run_simulation()
    
    if success:
        print("\n✅ Simulation process completed")
        print(f"Lines written: {monitor.metrics['lines_written']:,}")
        print(f"Expected: {monitor.expected_lines:,}")
    else:
        print("\n⚠️  Simulation did not complete successfully")

if __name__ == "__main__":
    main()