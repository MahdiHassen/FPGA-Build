#!/bin/bash

echo "================================================"
echo "FPGA Pipeline - Detailed Metrics Collection"
echo "================================================"
echo

# Clean previous results
rm -f ../res/pipeline_metrics_detailed.txt
rm -f ../outfiles/output_metrics_detailed.bin
rm -f ../vcd/metrics_detailed.vcd

# Compile with the fixed metrics testbench
echo "Compiling design with detailed metrics tracking..."
iverilog -Wall -Winfloop \
    -o ../outfiles/output_metrics_detailed.bin \
    ../testbenches/top_tb_metrics_fixed.v \
    ../design/Controller.v \
    ../design/image.v \
    ../design/image2.v \
    ../design/display.v \
    ../design/RWM_1.v \
    ../design/RWM_2.v \
    ../design/camera.v \
    ../design/Grayscaler.v \
    ../design/filter5x5.v \
    ../design/keypoints.v \
    ../design/sobel_filter.v \
    ../design/descriptor.v \
    ../design/matcher.v \
    ../design/stitcher.v \
    ../testbenches/top.v

if [ $? -ne 0 ]; then
    echo "❌ Compilation failed"
    exit 1
fi

echo "✅ Compilation successful"
echo
echo "Running simulation with detailed metrics..."
echo "This will take approximately 10-15 minutes..."
echo

# Run the simulation
vvp ../outfiles/output_metrics_detailed.bin

if [ $? -eq 0 ]; then
    echo
    echo "✅ Simulation completed successfully!"
    echo
    echo "================================================"
    echo "METRICS SUMMARY"
    echo "================================================"
    
    # Display key metrics
    if [ -f ../res/pipeline_metrics_detailed.txt ]; then
        echo
        echo "Stage Durations:"
        grep -A1 "STAGE DURATION ANALYSIS" ../res/pipeline_metrics_detailed.txt | tail -n +3 | head -20
        
        echo
        echo "Matching Performance:"
        grep -A6 "KEYPOINT MATCHING:" ../res/pipeline_metrics_detailed.txt
        
        echo
        echo "Overall Efficiency:"
        grep "Overall Pipeline Efficiency" ../res/pipeline_metrics_detailed.txt
        
        echo
        echo "Full metrics saved to: ../res/pipeline_metrics_detailed.txt"
    fi
else
    echo "❌ Simulation failed"
fi