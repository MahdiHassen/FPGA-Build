#!/bin/bash

# Debug run script for FPGA Video Stitching
# This provides maximum verbosity for troubleshooting

echo "============================================"
echo "     FPGA Video Stitching - Debug Mode"
echo "============================================"
echo ""

# Check files
echo "Checking input files..."
ls -lh ../res/left.txt ../res/right.txt 2>/dev/null || echo "Input files missing!"
echo ""

# Clean
echo "Cleaning previous outputs..."
rm -f ../res/out.txt
rm -f ../outfiles/output_debug.bin
echo ""

# Compile with debug testbench
echo "Compiling with debug testbench..."
iverilog -Wall -Winfloop \
    -o ../outfiles/output_debug.bin \
    ../testbenches/top_tb_debug.v \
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
    echo "Compilation failed!"
    exit 1
fi

echo "Compilation successful!"
echo ""

# Run simulation with output to both console and file
echo "Starting simulation with debug output..."
echo "This will show progress updates every 100,000 cycles"
echo "============================================"
echo ""

# Run vvp and tee output to a log file
vvp ../outfiles/output_debug.bin 2>&1 | tee simulation_debug.log &
VVP_PID=$!

# Monitor output file in background
(
    while kill -0 $VVP_PID 2>/dev/null; do
        if [ -f "../res/out.txt" ]; then
            lines=$(wc -l < ../res/out.txt 2>/dev/null || echo 0)
            if [ $lines -gt 0 ]; then
                echo -ne "\r[Output Monitor] Lines written: $lines / 607500 ($(echo "scale=1; $lines * 100 / 607500" | bc)%)    "
            fi
        fi
        sleep 2
    done
    echo ""
) &
MONITOR_PID=$!

# Wait for simulation to complete
wait $VVP_PID
RESULT=$?

# Kill monitor
kill $MONITOR_PID 2>/dev/null

echo ""
echo "============================================"
if [ $RESULT -eq 0 ]; then
    echo "Simulation completed successfully!"
else
    echo "Simulation failed with exit code: $RESULT"
fi

# Check output
if [ -f "../res/out.txt" ]; then
    lines=$(wc -l < ../res/out.txt)
    echo "Output file has $lines lines (expected 607500)"
else
    echo "No output file generated!"
fi

echo ""
echo "Debug log saved to: simulation_debug.log"
echo "============================================"