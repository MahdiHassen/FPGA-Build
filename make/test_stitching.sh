#!/bin/bash

echo "FPGA Video Stitching Test Script"
echo "================================="
echo ""

# Step 1: Check if Python virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    pip install numpy pillow opencv-contrib-python
else
    source venv/bin/activate
fi

# Step 2: Convert images if needed
echo ""
echo "Step 1: Image Preparation"
echo "-------------------------"
echo "Your images should be:"
echo "  - Two overlapping views (left and right)"
echo "  - Will be automatically resized to 450x450 pixels"
echo ""
read -p "Do you want to convert new images? (y/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 convert_images.py
fi

# Step 3: Clean previous outputs
echo ""
echo "Step 2: Cleaning previous outputs..."
rm -f ../res/out.txt
rm -f ../outfiles/*.bin

# Step 4: Compile the design
echo ""
echo "Step 3: Compiling Verilog design..."
echo "(This will take several minutes)"
make create

# Step 5: Check if output was generated
echo ""
echo "Step 4: Checking output..."
if [ -f "../res/out.txt" ]; then
    lines=$(wc -l < ../res/out.txt)
    echo "Output file generated with $lines lines"
    
    # Step 6: Convert output to image
    echo ""
    echo "Step 5: Converting output to image..."
    cd ../res
    python3 hexToImage.py
    echo "Stitched image should be saved as OUT.jpg in res/ directory"
else
    echo "Warning: No output file generated. The simulation may need more time."
    echo "You can check the waveform with: make simulate"
fi

echo ""
echo "Test complete!"