"""
Test detection with your own image
Usage: python test_actual_image.py <image_path>
Example: python test_actual_image.py car.jpg
"""
import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import sys
from app.utils.detector import PlateDetector
from app.utils.ocr import OCRReader
import cv2

if len(sys.argv) < 2:
    print("Usage: python test_actual_image.py <image_path>")
    print("Example: python test_actual_image.py car.jpg")
    sys.exit(1)

image_path = sys.argv[1]

print("=" * 60)
print(f"TESTING: {image_path}")
print("=" * 60)

# Check file exists
if not os.path.exists(image_path):
    print(f"✗ File not found: {image_path}")
    sys.exit(1)

# Initialize
print("\n[1] Initializing...")
detector = PlateDetector()
ocr_reader = OCRReader()

# Read image
print("\n[2] Reading image...")
image = cv2.imread(image_path)
if image is None:
    print(f"✗ Could not read image: {image_path}")
    sys.exit(1)
h, w = image.shape[:2]
print(f"✓ Image: {w}x{h} pixels")

# Detect
print("\n[3] Detecting plates...")
detections, original_image = detector.detect_plates(image_path)
print(f"✓ Detected: {len(detections)} plate(s)")

if len(detections) == 0:
    print("\n⚠️  No plates detected")
    print("\nTroubleshooting:")
    print("  1. Ensure license plate is clearly visible")
    print("  2. Check image quality and lighting")
    print("  3. Lower CONFIDENCE_THRESHOLD in config.py (currently 0.5)")
    sys.exit(0)

# Extract text
print("\n[4] Extracting text...")
results = []
for i, detection in enumerate(detections, 1):
    x1, y1, x2, y2 = detection['bbox']
    confidence = detection['confidence']
    
    plate_text = ocr_reader.extract_text(detection['plate_image'])
    
    result = {
        'plate_number': i,
        'bbox': [x1, y1, x2, y2],
        'confidence': confidence,
        'text': plate_text
    }
    results.append(result)
    
    print(f"\n  Plate #{i}:")
    print(f"    Position: ({x1}, {y1}) to ({x2}, {y2})")
    print(f"    Size: {x2-x1}x{y2-y1} pixels")
    print(f"    Confidence: {confidence:.1%}")
    print(f"    Text: '{plate_text}'")
    
    # Save cropped plate
    plate_filename = f"plate_{i}.jpg"
    cv2.imwrite(plate_filename, detection['plate_image'])
    print(f"    Saved: {plate_filename}")

# Save annotated image
print("\n[5] Saving annotated image...")
plate_texts = [r['text'] for r in results]
annotated = detector.draw_detections(original_image, detections, plate_texts)
output_path = "output_annotated.jpg"
cv2.imwrite(output_path, annotated)
print(f"✓ Saved: {output_path}")

print("\n" + "=" * 60)
print("RESULTS SUMMARY")
print("=" * 60)
for r in results:
    print(f"Plate #{r['plate_number']}: {r['text']} (confidence: {r['confidence']:.1%})")

print("\nOutput files:")
print(f"  - {output_path} (annotated image)")
for i in range(len(results)):
    print(f"  - plate_{i+1}.jpg (cropped plate)")
