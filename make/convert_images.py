#!/usr/bin/env python3
from PIL import Image
import sys

def convert_image_to_hex(input_image_path, output_txt_path):
    """Convert an image to hex format for Verilog $readmemh"""
    im = Image.open(input_image_path)
    
    # Resize to 450x450 if needed
    if im.size != (450, 450):
        print(f"Resizing {input_image_path} from {im.size} to (450, 450)")
        im = im.resize((450, 450), Image.LANCZOS)
    
    # Convert to RGB if not already
    if im.mode != 'RGB':
        im = im.convert('RGB')
    
    fil = open(output_txt_path, 'w')
    pixel = im.load()
    row, column = im.size
    
    for y in range(column):
        for x in range(row):
            pix = pixel[x, y]
            # Note: The order is BGR, not RGB (based on original code)
            r = hex(pix[2])  # Blue channel
            g = hex(pix[1])  # Green channel  
            b = hex(pix[0])  # Red channel
            
            # Pad single digit hex values
            if len(str(r)) == 3:
                r = str(r)[0:2] + "0" + str(r)[2]
            if len(str(g)) == 3:
                g = str(g)[0:2] + "0" + str(g)[2]
            if len(str(b)) == 3:
                b = str(b)[0:2] + "0" + str(b)[2]
            
            fil.write(r[2:4] + '\n' + g[2:4] + '\n' + b[2:4] + '\n')
    
    fil.close()
    print(f"Converted {input_image_path} to {output_txt_path}")
    print(f"  Image size: {im.size}")
    print(f"  Total pixels: {row * column}")
    print(f"  Hex lines written: {row * column * 3}")

if __name__ == "__main__":
    print("Image to Hex Converter for FPGA Video Stitching")
    print("=" * 50)
    
    # Convert left image
    left_image = input("Enter path to LEFT image (or press Enter to use existing): ").strip()
    if left_image:
        convert_image_to_hex(left_image, "../res/left.txt")
    else:
        print("Using existing left.txt")
    
    # Convert right image  
    right_image = input("Enter path to RIGHT image (or press Enter to use existing): ").strip()
    if right_image:
        convert_image_to_hex(right_image, "../res/right.txt")
    else:
        print("Using existing right.txt")
    
    print("\nImages converted successfully!")
    print("Now run: make create")