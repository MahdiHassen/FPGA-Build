#!/usr/bin/env python3
"""
Enhanced monitor with real-time metrics collection and display
"""

import subprocess
import time
import os
import sys
import re
from datetime import datetime
from collections import defaultdict

def clear_line():
    """Clear current line properly"""
    sys.stdout.write('\033[2K\033[G')
    sys.stdout.flush()

class MetricsMonitor:
    def __init__(self):
        self.metrics = defaultdict(dict)
        self.start_time = None
        self.process = None
        self.expected_outputs = 1215000
        self.clock_freq = 100_000_000  # 100 MHz assumed
        
    def parse_metrics_line(self, line):
        """Parse metrics output from simulation"""
        # Look for cycle markers
        cycle_match = re.search(r'\[Metrics\] (.+) started at cycle (\d+)', line)
        if cycle_match:
            stage = cycle_match.group(1)
            cycle = int(cycle_match.group(2))
            self.metrics[stage]['start_cycle'] = cycle
            self.metrics[stage]['start_time'] = time.time() - self.start_time
            return f"📊 {stage} started at cycle {cycle:,}"
        
        # Look for first output
        output_match = re.search(r'\[(\d+)\] First output generated', line)
        if output_match:
            cycle = int(output_match.group(1))
            self.metrics['First Output']['cycle'] = cycle
            return f"🎯 First output at cycle {cycle:,}"
        
        # Look for progress updates
        progress_match = re.search(r'\[Progress\] Cycle:\s+(\d+)', line)
        if progress_match:
            return None  # Don't print progress lines
            
        return None
    
    def calculate_latencies(self):
        """Calculate latency metrics from collected data"""
        latencies = {}
        
        # Get stage start cycles
        stages = [
            'Image loading', 'Grayscale conversion', 'Filtering',
            'Keypoint detection', 'Descriptor generation', 
            'Matching', 'Stitcher output'
        ]
        
        prev_cycle = 0
        for stage in stages:
            if stage in self.metrics and 'start_cycle' in self.metrics[stage]:
                cycle = self.metrics[stage]['start_cycle']
                if prev_cycle > 0:
                    latencies[stage] = {
                        'cycles': cycle - prev_cycle,
                        'time_ms': ((cycle - prev_cycle) / self.clock_freq) * 1000
                    }
                prev_cycle = cycle
        
        # Calculate first-to-first latency
        if 'Image loading' in self.metrics and 'First Output' in self.metrics:
            if 'start_cycle' in self.metrics['Image loading'] and 'cycle' in self.metrics['First Output']:
                first_in = self.metrics['Image loading']['start_cycle']
                first_out = self.metrics['First Output']['cycle']
                latencies['First-to-First'] = {
                    'cycles': first_out - first_in,
                    'time_ms': ((first_out - first_in) / self.clock_freq) * 1000
                }
        
        return latencies
    
    def print_metrics_table(self):
        """Print formatted metrics table"""
        latencies = self.calculate_latencies()
        
        print("\n" + "="*70)
        print(" "*20 + "PIPELINE PERFORMANCE METRICS")
        print("="*70)
        print(f"Clock Frequency: {self.clock_freq/1e6:.0f} MHz")
        print("-"*70)
        print(f"{'Stage':<25} | {'Start Cycle':>12} | {'Latency':>10} | {'Time (ms)':>10}")
        print("-"*70)
        
        for stage, data in self.metrics.items():
            if 'start_cycle' in data:
                cycle = data['start_cycle']
                
                # Get latency if available
                latency_str = "-"
                time_str = "-"
                if stage in latencies:
                    latency_str = f"{latencies[stage]['cycles']:,}"
                    time_str = f"{latencies[stage]['time_ms']:.3f}"
                
                print(f"{stage:<25} | {cycle:>12,} | {latency_str:>10} | {time_str:>10}")
        
        print("-"*70)
        
        # Print overall metrics
        if 'First-to-First' in latencies:
            print(f"\n{'First Input → First Output':<25}: {latencies['First-to-First']['cycles']:,} cycles "
                  f"({latencies['First-to-First']['time_ms']:.3f} ms)")
        
        print("="*70)
    
    def run_with_metrics(self):
        """Run simulation with metrics collection"""
        print("\n" + "="*70)
        print(" "*15 + "FPGA VIDEO STITCHING WITH METRICS")
        print("="*70)
        
        # Check input files
        if not os.path.exists("../res/left.txt") or not os.path.exists("../res/right.txt"):
            print("❌ Input files missing! Run convert_images.py first")
            return False
        
        # Clean outputs
        if os.path.exists("../res/out.txt"):
            os.remove("../res/out.txt")
        if os.path.exists("../res/pipeline_metrics.txt"):
            os.remove("../res/pipeline_metrics.txt")
        
        print("\nCompiling design with metrics testbench...")
        
        # Compile with metrics testbench
        compile_cmd = [
            "iverilog", "-Wall", "-Winfloop",
            "-o", "../outfiles/output_metrics.bin",
            "../testbenches/top_tb_metrics.v",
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
        print("Starting simulation with metrics collection...")
        print("-"*70)
        
        self.start_time = time.time()
        
        # Run simulation
        self.process = subprocess.Popen(
            ["vvp", "../outfiles/output_metrics.bin"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        # Track output lines
        output_lines = 0
        last_check = time.time()
        metrics_printed = False
        last_status_time = time.time()
        
        print("\nCollecting metrics in real-time:\n")
        print("Progress:")
        print("-" * 70)
        
        # Start a background thread to read stdout
        import threading
        output_queue = []
        
        def read_output():
            for line in iter(self.process.stdout.readline, ''):
                if line:
                    output_queue.append(line.strip())
        
        reader_thread = threading.Thread(target=read_output)
        reader_thread.daemon = True
        reader_thread.start()
        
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
        
        try:
            while self.process.poll() is None:
                # Process any queued output
                while output_queue:
                    line = output_queue.pop(0)
                    metric_info = self.parse_metrics_line(line)
                    if metric_info:
                        print(f"\n{metric_info}")
                
                # Update status line every 0.5 seconds
                if time.time() - last_status_time > 0.5:
                    elapsed = time.time() - self.start_time
                    elapsed_min = elapsed / 60
                    
                    # Estimate progress based on time (assuming ~12 min total)
                    estimated_progress = min(100, (elapsed_min / 12) * 100)
                    
                    # Get current stage
                    current_stage = "Initializing"
                    for start, end, name in stages:
                        if start <= estimated_progress <= end:
                            current_stage = name
                            break
                    
                    # Check output file
                    if os.path.exists("../res/out.txt"):
                        try:
                            with open("../res/out.txt", 'r') as f:
                                new_lines = sum(1 for _ in f)
                                if new_lines != output_lines:
                                    if output_lines == 0:
                                        print(f"\n✨ Output generation started!")
                                    output_lines = new_lines
                        except:
                            pass
                    
                    # Format time
                    mins = int(elapsed / 60)
                    secs = int(elapsed % 60)
                    time_str = f"{mins:02d}:{secs:02d}"
                    
                    # Update status line
                    clear_line()
                    if output_lines > 0:
                        percent = (output_lines / self.expected_outputs) * 100
                        status = f"{current_stage} | {percent:5.1f}% | Lines: {output_lines:,} | Time: {time_str}"
                    else:
                        status = f"{current_stage} | ~{estimated_progress:3.0f}% | Waiting for output | Time: {time_str}"
                    
                    sys.stdout.write(status)
                    sys.stdout.flush()
                    last_status_time = time.time()
                
                time.sleep(0.1)
            
            # Wait for process to complete
            self.process.wait()
            
            clear_line()
            print("\n" + "-"*70)
            print("✅ Simulation complete!\n")
            
            # Print metrics table
            self.print_metrics_table()
            
            # Read and display metrics file
            if os.path.exists("../res/pipeline_metrics.txt"):
                print("\n📄 Detailed metrics saved to: pipeline_metrics.txt")
                
                # Show summary from file
                with open("../res/pipeline_metrics.txt", 'r') as f:
                    lines = f.readlines()
                    in_overall = False
                    for line in lines:
                        if "OVERALL PIPELINE METRICS" in line:
                            in_overall = True
                        if in_overall and "First Input to First Output" in line:
                            # Print the next few lines
                            idx = lines.index(line)
                            print("\n" + "".join(lines[idx:idx+3]))
                            break
            
            # Check output completeness
            if os.path.exists("../res/out.txt"):
                with open("../res/out.txt", 'r') as f:
                    final_lines = sum(1 for _ in f)
                
                if final_lines >= self.expected_outputs:
                    print(f"\n✅ Output complete: {final_lines:,} lines")
                    print("\nGenerate the stitched image:")
                    print("  cd ../res")
                    print("  python3 hexToImage.py")
                else:
                    print(f"\n⚠️  Partial output: {final_lines:,} lines")
            
            elapsed_total = time.time() - self.start_time
            print(f"\nTotal execution time: {elapsed_total:.1f} seconds")
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user")
            self.process.terminate()
            return False
        
        return True

def main():
    monitor = MetricsMonitor()
    monitor.run_with_metrics()

if __name__ == "__main__":
    main()