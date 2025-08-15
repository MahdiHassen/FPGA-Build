#!/bin/bash

# FPGA Video Stitching - Complete Run Script with Monitoring
# This script provides real-time progress updates and metrics

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored headers
print_header() {
    echo -e "${BLUE}============================================${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}============================================${NC}"
}

# Function to print status
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# Main execution
main() {
    print_header "FPGA Video Stitching Pipeline"
    echo ""
    
    # Step 1: Setup Python environment
    echo -e "${YELLOW}Step 1: Setting up Python environment...${NC}"
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        source venv/bin/activate
        pip install numpy pillow opencv-contrib-python
        print_status "Python environment created"
    else
        source venv/bin/activate
        print_status "Python environment activated"
    fi
    echo ""
    
    # Step 2: Check/Convert images
    echo -e "${YELLOW}Step 2: Checking input images...${NC}"
    if [ -f "../res/left.txt" ] && [ -f "../res/right.txt" ]; then
        left_lines=$(wc -l < ../res/left.txt)
        right_lines=$(wc -l < ../res/right.txt)
        expected=607500  # 450*450*3
        
        if [ "$left_lines" -eq "$expected" ] && [ "$right_lines" -eq "$expected" ]; then
            print_status "Input images ready (450x450 RGB)"
            echo "  Left image: $left_lines lines"
            echo "  Right image: $right_lines lines"
        else
            print_warning "Input files exist but may be incorrect size"
            read -p "Do you want to reconvert images? (y/n): " -n 1 -r
            echo ""
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                python3 convert_images.py
            fi
        fi
    else
        print_warning "Input hex files not found"
        echo "Please provide images to convert:"
        python3 convert_images.py
    fi
    echo ""
    
    # Step 3: Clean previous outputs
    echo -e "${YELLOW}Step 3: Cleaning previous outputs...${NC}"
    rm -f ../res/out.txt
    rm -f ../outfiles/*.bin
    print_status "Previous outputs cleaned"
    echo ""
    
    # Step 4: Run simulation with monitoring
    echo -e "${YELLOW}Step 4: Running simulation with real-time monitoring...${NC}"
    echo ""
    
    # Use the monitoring script
    python3 monitor_simulation.py
    
    echo ""
    
    # Step 5: Check results
    echo -e "${YELLOW}Step 5: Checking simulation results...${NC}"
    if [ -f "../res/out.txt" ]; then
        lines=$(wc -l < ../res/out.txt)
        size=$(du -h ../res/out.txt | cut -f1)
        expected=607500
        percent=$(echo "scale=2; $lines * 100 / $expected" | bc)
        
        echo "Output statistics:"
        echo "  Lines written: $lines / $expected ($percent%)"
        echo "  File size: $size"
        
        if [ "$lines" -eq "$expected" ]; then
            print_status "Simulation completed successfully!"
            
            # Step 6: Generate output image
            echo ""
            echo -e "${YELLOW}Step 6: Generating output image...${NC}"
            cd ../res
            python3 hexToImage.py
            
            if [ -f "OUT.jpg" ]; then
                print_status "Output image generated: OUT.jpg"
                
                # Get image info
                python3 -c "
from PIL import Image
im = Image.open('OUT.jpg')
print(f'  Output image size: {im.size}')
print(f'  Output image mode: {im.mode}')
"
                echo ""
                print_header "SUCCESS!"
                echo "Stitched panorama saved as:"
                echo "  $(pwd)/OUT.jpg"
            else
                print_error "Failed to generate output image"
            fi
        else
            print_warning "Simulation incomplete ($percent% complete)"
            echo "You may need to:"
            echo "  1. Run simulation longer"
            echo "  2. Check for errors in the design"
            echo "  3. View waveforms: make simulate"
        fi
    else
        print_error "No output file generated"
        echo "Check the simulation logs for errors"
    fi
    
    echo ""
    print_header "Pipeline Complete"
}

# Run main function
main "$@"