"""
Test enhanced system with validation
"""
import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import sys
from app.utils.detector import PlateDetector
from app.utils.ocr import OCRReader
from app.utils.image_validator import ImageValidator
import cv2

if len(sys.argv) < 2:
    print("Usage: python test_with_validation.py <image_path>")
    sys.exit(1)

image_path = sys.argv[1]

print("=" * 60)
print("ENHANCED DETECTION WITH VALIDATION")
print("=" * 60)

# Initialize
print("\n[1] Initializing...")
detector = PlateDetector()
ocr_reader = OCRReader()
validator = ImageValidator()

# Validate image
print(f"\n[2] Validating: {image_path}")
is_valid, message, image = validator.validate(image_path)
quality = validator.get_quality_score(image)

print(f"    Quality Score: {quality['score']}/100")
print(f"    Resolution: {quality['metrics']['resolution']}")
print(f"    Brightness: {quality['metrics']['brightness']}")
print(f"    Sharpness: {quality['metrics']['sharpness']}")

if not is_valid:
    print(f"\n⚠️  Validation Failed: {message}")
    print("\nAttempting to enhance...")
    enhanced = validator.enhance(image)
    enhanced_path = "enhanced_" + os.path.basename(image_path)
    cv2.imwrite(enhanced_path, enhanced)
    image_path = enhanced_path
    print(f"✓ Saved enhanced: {enhanced_path}")
    
    # Re-validate
    is_valid, message, image = validator.validate(enhanced_path)
    quality = validator.get_quality_score(image)
    print(f"    New Quality Score: {quality['score']}/100")

# Detect
print("\n[3] Detecting plates...")
detections, _ = detector.detect_plates(image_path)
print(f"✓ Found: {len(detections)} plate(s)")

if len(detections) == 0:
    print("\n⚠️  No plates detected")
    sys.exit(0)

# Extract text
print("\n[4] Extracting text (with enhanced OCR)...")
for i, detection in enumerate(detections, 1):
    confidence = detection['confidence']
    plate_text = ocr_reader.extract_text(detection['plate_image'], enhance=True)
    
    print(f"\n  Plate #{i}:")
    print(f"    Confidence: {confidence:.1%}")
    print(f"    Text: '{plate_text}'")

print("\n" + "=" * 60)
print("COMPLETE")
print("=" * 60)
