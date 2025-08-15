#!/usr/bin/env python3
import json
import re
import os

def parse_noc_latency_file(filepath):
    """Parse NoC latency files (2x2.txt, 3x3.txt, 4x4.txt)"""
    data = {}
    
    if not os.path.exists(filepath):
        return None
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    if not content.strip():
        return None
    
    # Parse packet latency
    packet_lat = re.search(r'Packet latency average = ([\d.]+).*\n.*minimum = ([\d.]+).*\n.*maximum = ([\d.]+)', content)
    if packet_lat:
        data['packet_latency'] = {
            'average': float(packet_lat.group(1)),
            'minimum': float(packet_lat.group(2)),
            'maximum': float(packet_lat.group(3))
        }
    
    # Parse network latency
    network_lat = re.search(r'Network latency average = ([\d.]+).*\n.*minimum = ([\d.]+).*\n.*maximum = ([\d.]+)', content)
    if network_lat:
        data['network_latency'] = {
            'average': float(network_lat.group(1)),
            'minimum': float(network_lat.group(2)),
            'maximum': float(network_lat.group(3))
        }
    
    # Parse flit latency
    flit_lat = re.search(r'Flit latency average = ([\d.]+).*\n.*minimum = ([\d.]+).*\n.*maximum = ([\d.]+)', content)
    if flit_lat:
        data['flit_latency'] = {
            'average': float(flit_lat.group(1)),
            'minimum': float(flit_lat.group(2)),
            'maximum': float(flit_lat.group(3))
        }
    
    # Parse fragmentation
    frag = re.search(r'Fragmentation average = ([\d.]+).*\n.*minimum = ([\d.]+).*\n.*maximum = ([\d.]+)', content)
    if frag:
        data['fragmentation'] = {
            'average': float(frag.group(1)),
            'minimum': float(frag.group(2)),
            'maximum': float(frag.group(3))
        }
    
    # Parse injected packet rate
    inj_packet = re.search(r'Injected packet rate average = ([\d.]+).*\n.*minimum = ([\d.]+).*\n.*maximum = ([\d.]+)', content)
    if inj_packet:
        data['injected_packet_rate'] = {
            'average': float(inj_packet.group(1)),
            'minimum': float(inj_packet.group(2)),
            'maximum': float(inj_packet.group(3))
        }
    
    # Parse accepted packet rate
    acc_packet = re.search(r'Accepted packet rate average = ([\d.]+).*\n.*minimum = ([\d.]+).*\n.*maximum = ([\d.]+)', content)
    if acc_packet:
        data['accepted_packet_rate'] = {
            'average': float(acc_packet.group(1)),
            'minimum': float(acc_packet.group(2)),
            'maximum': float(acc_packet.group(3))
        }
    
    # Parse injected flit rate
    inj_flit = re.search(r'Injected flit rate average = ([\d.]+).*\n.*minimum = ([\d.]+).*\n.*maximum = ([\d.]+)', content)
    if inj_flit:
        data['injected_flit_rate'] = {
            'average': float(inj_flit.group(1)),
            'minimum': float(inj_flit.group(2)),
            'maximum': float(inj_flit.group(3))
        }
    
    # Parse accepted flit rate
    acc_flit = re.search(r'Accepted flit rate average = ([\d.]+).*\n.*minimum = ([\d.]+).*\n.*maximum = ([\d.]+)', content)
    if acc_flit:
        data['accepted_flit_rate'] = {
            'average': float(acc_flit.group(1)),
            'minimum': float(acc_flit.group(2)),
            'maximum': float(acc_flit.group(3))
        }
    
    # Parse packet sizes
    inj_size = re.search(r'Injected packet size average = ([\d.]+)', content)
    if inj_size:
        data['injected_packet_size_avg'] = float(inj_size.group(1))
    
    acc_size = re.search(r'Accepted packet size average = ([\d.]+)', content)
    if acc_size:
        data['accepted_packet_size_avg'] = float(acc_size.group(1))
    
    # Parse hops
    hops = re.search(r'Hops average = ([\d.]+)', content)
    if hops:
        data['hops_average'] = float(hops.group(1))
    
    # Parse runtime
    runtime = re.search(r'Total run time ([\d.]+)', content)
    if runtime:
        data['total_runtime'] = float(runtime.group(1))
    
    return data

def parse_pipeline_metrics(filepath):
    """Parse pipeline metrics files"""
    data = {
        'stages': {},
        'overall': {},
        'timing': {}
    }
    
    if not os.path.exists(filepath):
        return None
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Parse total simulation info
    total_cycles = re.search(r'Total Simulation Cycles:\s+([\d,]+)', content)
    if total_cycles:
        data['overall']['total_cycles'] = int(total_cycles.group(1).replace(',', ''))
    
    clock_freq = re.search(r'Clock Frequency.*:\s*([\d.]+)\s*MHz', content)
    if clock_freq:
        data['overall']['clock_frequency_mhz'] = float(clock_freq.group(1))
    
    total_time = re.search(r'Total Simulation Time:\s*([\d.]+)\s*ms', content)
    if total_time:
        data['overall']['total_time_ms'] = float(total_time.group(1))
    
    # Parse stage timings
    stages_info = [
        ('image_loading', r'Image Loading:.*?Start Cycle:\s+([\d,]+).*?Time:\s*([\d.]+)\s*ms', True),
        ('grayscale', r'Grayscale Conversion:.*?Start Cycle:\s+([\d,]+).*?Latency:\s*([\d.]+)\s*ms', False),
        ('filtering', r'Gaussian Filtering:.*?Start Cycle:\s+([\d,]+).*?Latency:\s*([\d.]+)\s*ms', False),
        ('keypoint', r'Keypoint Detection:.*?Start Cycle:\s+([\d,]+).*?Latency:\s*([\d.]+)\s*ms', False),
        ('descriptor', r'Descriptor Generation:.*?Start Cycle:\s+([\d,]+).*?Latency:\s*([\d.]+)\s*ms', False),
        ('matching', r'Keypoint Matching:.*?Start Cycle:\s+([\d,]+).*?Latency:\s*([\d.]+)\s*ms', False),
        ('stitching', r'Frame Stitching:.*?Start Cycle:\s+([\d,]+).*?Latency:\s*([\d.]+)\s*ms', False)
    ]
    
    for stage_name, pattern, is_first in stages_info:
        match = re.search(pattern, content, re.DOTALL)
        if match:
            data['stages'][stage_name] = {
                'start_cycle': int(match.group(1).replace(',', '')),
                'latency_ms': float(match.group(2))
            }
    
    # Parse detailed metrics if available
    if 'detailed' in filepath:
        # Parse duration analysis
        duration_patterns = [
            ('image_loading', r'IMAGE LOADING:.*?Total Duration:\s+([\d,]+) cycles.*?Active Cycles:\s+([\d,]+) cycles.*?Efficiency:\s+([\d.]+)%'),
            ('grayscale', r'GRAYSCALE CONVERSION:.*?Total Duration:\s+([\d,]+) cycles.*?Active Cycles:\s+([\d,]+) cycles.*?Efficiency:\s+([\d.]+)%'),
            ('filtering', r'GAUSSIAN FILTERING:.*?Total Duration:\s+([\d,]+) cycles.*?Active Cycles:\s+([\d,]+) cycles.*?Efficiency:\s+([\d.]+)%'),
            ('keypoint', r'KEYPOINT DETECTION:.*?Total Duration:\s+([\d,]+) cycles.*?Active Cycles:\s+([\d,]+) cycles.*?Efficiency:\s+([\d.]+)%'),
            ('descriptor', r'DESCRIPTOR GENERATION:.*?Total Duration:\s+([\d,]+) cycles.*?Active Cycles:\s+([\d,]+) cycles.*?Efficiency:\s+([\d.]+)%'),
            ('stitching', r'FRAME STITCHING:.*?Total Duration:\s+([\d,]+) cycles.*?Active Cycles:\s+([\d,]+) cycles.*?Efficiency:\s+([\d.]+)%')
        ]
        
        for stage_name, pattern in duration_patterns:
            match = re.search(pattern, content, re.DOTALL)
            if match:
                if stage_name not in data['stages']:
                    data['stages'][stage_name] = {}
                data['stages'][stage_name].update({
                    'total_duration_cycles': int(match.group(1).replace(',', '')),
                    'active_cycles': int(match.group(2).replace(',', '')),
                    'efficiency_percent': float(match.group(3))
                })
    
    # Parse latency metrics
    first_output = re.search(r'First Input to First Output Latency:.*?Cycles:\s+([\d,]+).*?Time:\s*([\d.]+)\s*ms', content, re.DOTALL)
    if first_output:
        data['timing']['first_output_latency'] = {
            'cycles': int(first_output.group(1).replace(',', '')),
            'time_ms': float(first_output.group(2))
        }
    
    end_to_end = re.search(r'Total End-to-End Latency:.*?Cycles:\s+([\d,]+).*?Time:\s*([\d.]+)\s*ms', content, re.DOTALL)
    if end_to_end:
        data['timing']['end_to_end_latency'] = {
            'cycles': int(end_to_end.group(1).replace(',', '')),
            'time_ms': float(end_to_end.group(2))
        }
    
    # Parse output statistics
    total_outputs = re.search(r'Total outputs generated:\s+([\d,]+)', content)
    if total_outputs:
        data['overall']['total_outputs'] = int(total_outputs.group(1).replace(',', ''))
    
    expected_outputs = re.search(r'Expected outputs:\s+([\d,]+)', content)
    if expected_outputs:
        data['overall']['expected_outputs'] = int(expected_outputs.group(1).replace(',', ''))
    
    completion = re.search(r'Completion:\s*([\d.]+)%', content)
    if completion:
        data['overall']['completion_percent'] = float(completion.group(1))
    
    # Parse efficiency
    overall_eff = re.search(r'Overall Pipeline Efficiency:\s*([\d.]+)%', content)
    if overall_eff:
        data['overall']['pipeline_efficiency_percent'] = float(overall_eff.group(1))
    
    throughput = re.search(r'Throughput:\s*([\d.]+)\s*pixels/second', content)
    if throughput:
        data['overall']['throughput_pixels_per_sec'] = float(throughput.group(1))
    
    return data

def main():
    base_path = '/Users/mahdi/Documents/FPGA-Build'
    
    all_data = {
        'noc_latency': {},
        'pipeline_metrics': {}
    }
    
    # Parse NoC latency files
    noc_files = ['2x2.txt', '3x3.txt', '4x4.txt']
    for filename in noc_files:
        filepath = os.path.join(base_path, filename)
        matrix_size = filename.replace('.txt', '')
        data = parse_noc_latency_file(filepath)
        if data:
            all_data['noc_latency'][matrix_size] = data
            print(f"✓ Extracted data from {filename}")
        else:
            print(f"✗ No data found in {filename}")
    
    # Parse pipeline metrics files
    pipeline_files = [
        ('basic', 'res/pipeline_metrics.txt'),
        ('detailed', 'res/pipeline_metrics_detailed.txt')
    ]
    
    for key, filepath in pipeline_files:
        full_path = os.path.join(base_path, filepath)
        data = parse_pipeline_metrics(full_path)
        if data:
            all_data['pipeline_metrics'][key] = data
            print(f"✓ Extracted data from {filepath}")
        else:
            print(f"✗ No data found in {filepath}")
    
    # Save to JSON
    output_file = os.path.join(base_path, 'extracted_data.json')
    with open(output_file, 'w') as f:
        json.dump(all_data, f, indent=2)
    
    print(f"\n✓ All data extracted and saved to 'extracted_data.json'")
    print(f"  Total NoC configurations: {len(all_data['noc_latency'])}")
    print(f"  Total pipeline metrics: {len(all_data['pipeline_metrics'])}")
    
    # Also create a pretty-printed version for easy reading
    pretty_output = os.path.join(base_path, 'extracted_data_pretty.json')
    with open(pretty_output, 'w') as f:
        json.dump(all_data, f, indent=4, sort_keys=True)
    
    print(f"✓ Pretty-printed version saved to 'extracted_data_pretty.json'")
    
    # Print summary statistics
    print("\n" + "="*50)
    print("DATA SUMMARY")
    print("="*50)
    
    if all_data['noc_latency']:
        print("\nNoC Latency Data:")
        for size, data in all_data['noc_latency'].items():
            if data and 'packet_latency' in data:
                print(f"  {size}: Packet Latency Avg = {data['packet_latency']['average']:.2f} cycles")
    
    if all_data['pipeline_metrics'] and 'detailed' in all_data['pipeline_metrics']:
        detailed = all_data['pipeline_metrics']['detailed']
        if 'overall' in detailed:
            print(f"\nPipeline Metrics:")
            if 'total_time_ms' in detailed['overall']:
                print(f"  Total Simulation Time: {detailed['overall']['total_time_ms']:.2f} ms")
            if 'pipeline_efficiency_percent' in detailed['overall']:
                print(f"  Pipeline Efficiency: {detailed['overall']['pipeline_efficiency_percent']:.1f}%")

if __name__ == "__main__":
    main()