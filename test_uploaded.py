"""
Test with the uploaded car image
"""
import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

from app.utils.detector import PlateDetector
from app.utils.ocr import OCRReader
import cv2
import numpy as np
from PIL import Image

print("=" * 60)
print("TESTING UPLOADED CAR IMAGE")
print("=" * 60)

# Note: You'll need to save the attached image as 'uploaded_car.jpg' first
image_path = "uploaded_car.jpg"

if not os.path.exists(image_path):
    print(f"\n⚠️  Image not found: {image_path}")
    print("\nPlease save your image as 'uploaded_car.jpg' in this directory")
    print("Then run this script again.")
    exit(1)

# Initialize
print("\n[1] Initializing...")
detector = PlateDetector()
ocr_reader = OCRReader()
print("✓ Ready")

# Read image
print(f"\n[2] Loading image...")
image = cv2.imread(image_path)
if image is None:
    print(f"✗ Could not read image")
    exit(1)
h, w = image.shape[:2]
print(f"✓ Loaded: {w}x{h} pixels")

# Detect
print("\n[3] Detecting license plates...")
print("    (Processing on CPU...)")
detections, original_image = detector.detect_plates(image_path)
print(f"\n✓ Detected: {len(detections)} plate(s)")

if len(detections) == 0:
    print("\n⚠️  No plates detected")
    print("\nThe image shows MH20DY2366 - let's try adjusting detection threshold...")
    exit(0)

# Extract text
print("\n[4] Extracting text from detected plates...")
for i, detection in enumerate(detections, 1):
    x1, y1, x2, y2 = detection['bbox']
    confidence = detection['confidence']
    
    print(f"\n  📋 Plate #{i}:")
    print(f"     Location: ({x1}, {y1}) → ({x2}, {y2})")
    print(f"     Size: {x2-x1}x{y2-y1} pixels")
    print(f"     Detection confidence: {confidence:.1%}")
    
    # Extract text with OCR
    plate_text = ocr_reader.extract_text(detection['plate_image'])
    
    if plate_text:
        print(f"     ✓ Extracted text: '{plate_text}'")
    else:
        print(f"     ⚠️  No text extracted")
    
    # Save cropped plate
    plate_file = f"detected_plate_{i}.jpg"
    cv2.imwrite(plate_file, detection['plate_image'])
    print(f"     💾 Saved: {plate_file}")

# Save annotated image
print("\n[5] Saving results...")
plate_texts = [ocr_reader.extract_text(d['plate_image']) for d in detections]
annotated = detector.draw_detections(original_image, detections, plate_texts)
output_file = "result_annotated.jpg"
cv2.imwrite(output_file, annotated)
print(f"✓ Saved annotated image: {output_file}")

print("\n" + "=" * 60)
print("✅ COMPLETE!")
print("=" * 60)
print(f"\nDetected {len(detections)} plate(s)")
print(f"\nExpected: MH20DY2366")
print(f"Check {output_file} to see the detection!")
