"""
Test detection with actual car image
Downloads a sample image and tests the detection system
"""
import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import requests
from app.utils.detector import PlateDetector
from app.utils.ocr import OCRReader
import cv2

print("=" * 60)
print("TESTING WITH ACTUAL CAR IMAGE")
print("=" * 60)

# Download sample car image
print("\n[1] Downloading sample car image...")
sample_url = "https://raw.githubusercontent.com/MicrocontrollersAndMore/OpenCV_3_License_Plate_Recognition_Python/master/imgOriginalScene.png"
image_path = "test_car.png"

try:
    response = requests.get(sample_url, timeout=10)
    with open(image_path, 'wb') as f:
        f.write(response.content)
    print(f"✓ Downloaded test image: {image_path}")
except Exception as e:
    print(f"✗ Download failed: {e}")
    print("\nPlease manually place a car image in this directory and update the script.")
    exit(1)

# Initialize detector and OCR
print("\n[2] Initializing detector and OCR...")
detector = PlateDetector()
ocr_reader = OCRReader()
print("✓ Initialized")

# Read and display image info
print("\n[3] Reading image...")
image = cv2.imread(image_path)
if image is None:
    print(f"✗ Could not read image: {image_path}")
    exit(1)
h, w = image.shape[:2]
print(f"✓ Image loaded: {w}x{h} pixels")

# Detect plates
print("\n[4] Detecting license plates...")
detections, original_image = detector.detect_plates(image_path)
print(f"✓ Found {len(detections)} plate(s)")

if len(detections) == 0:
    print("\n⚠️  No plates detected in this image")
    print("Tips:")
    print("  - Use an image with clear, visible license plates")
    print("  - Ensure good lighting and resolution")
    print("  - Try lowering CONFIDENCE_THRESHOLD in config.py")
else:
    # Extract text from each plate
    print("\n[5] Extracting text...")
    for i, detection in enumerate(detections, 1):
        x1, y1, x2, y2 = detection['bbox']
        confidence = detection['confidence']
        
        print(f"\n  Plate #{i}:")
        print(f"    Location: [{x1}, {y1}, {x2}, {y2}]")
        print(f"    Confidence: {confidence:.2%}")
        
        # Extract text
        plate_text = ocr_reader.extract_text(detection['plate_image'])
        print(f"    Text: '{plate_text}'")
        
        # Save cropped plate
        plate_filename = f"detected_plate_{i}.jpg"
        cv2.imwrite(plate_filename, detection['plate_image'])
        print(f"    Saved: {plate_filename}")
    
    # Draw detections and save
    print("\n[6] Creating annotated image...")
    annotated = detector.draw_detections(original_image, detections)
    output_path = "test_output.jpg"
    cv2.imwrite(output_path, annotated)
    print(f"✓ Saved annotated image: {output_path}")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)

# Show next steps
print("\nFiles created:")
print(f"  - {image_path} (original)")
if len(detections) > 0:
    print(f"  - test_output.jpg (with bounding boxes)")
    for i in range(len(detections)):
        print(f"  - detected_plate_{i+1}.jpg")

print("\nTo test with your own image:")
print("  1. Place your image in this directory (e.g., my_car.jpg)")
print("  2. Run: python test_actual_image.py my_car.jpg")
