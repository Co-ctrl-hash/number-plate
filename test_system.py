"""
Simple test script to verify the system works
"""
import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

from app.utils.detector import PlateDetector
from app.utils.ocr import OCRReader
import cv2
import numpy as np

print("=" * 50)
print("TESTING NUMBER PLATE DETECTION SYSTEM")
print("=" * 50)

# Test 1: Initialize modules
print("\n[1] Testing module initialization...")
try:
    detector = PlateDetector()
    print("✓ Detector initialized")
    
    ocr_reader = OCRReader()
    print("✓ OCR reader initialized")
except Exception as e:
    print(f"✗ Initialization failed: {e}")
    exit(1)

# Test 2: Create a test image with text
print("\n[2] Creating test image...")
try:
    # Create blank image
    test_img = np.zeros((400, 600, 3), dtype=np.uint8)
    test_img.fill(255)  # White background
    
    # Draw a rectangle (simulating a plate)
    cv2.rectangle(test_img, (150, 150), (450, 250), (100, 100, 100), -1)
    
    # Add text
    cv2.putText(test_img, "ABC 1234", (180, 210), 
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
    
    # Save test image
    test_path = "test_plate.jpg"
    cv2.imwrite(test_path, test_img)
    print(f"✓ Test image created: {test_path}")
except Exception as e:
    print(f"✗ Test image creation failed: {e}")
    exit(1)

# Test 3: Test detection (will likely not detect on simple test image)
print("\n[3] Testing YOLO detection...")
try:
    detections, _ = detector.detect_plates(test_path)
    print(f"✓ Detection ran successfully ({len(detections)} plates found)")
    print("  Note: Simple test image may not be detected by YOLO")
except Exception as e:
    print(f"✗ Detection failed: {e}")

# Test 4: Test OCR directly
print("\n[4] Testing OCR extraction...")
try:
    test_plate_crop = test_img[150:250, 150:450]
    text = ocr_reader.extract_text(test_plate_crop)
    print(f"✓ OCR extracted: '{text}'")
except Exception as e:
    print(f"✗ OCR failed: {e}")

# Test 5: Check Flask imports
print("\n[5] Testing Flask API imports...")
try:
    from app.routes import api_bp
    from flask import Flask
    
    app = Flask(__name__)
    app.register_blueprint(api_bp)
    print("✓ Flask API imports successful")
except Exception as e:
    print(f"✗ Flask imports failed: {e}")

# Cleanup
if os.path.exists(test_path):
    os.remove(test_path)

print("\n" + "=" * 50)
print("TEST COMPLETE")
print("=" * 50)
print("\nNext steps:")
print("1. Run: python app.py")
print("2. Test endpoint: curl http://localhost:5000/health")
print("3. Upload real car image to /detect endpoint")
print("\nFor testing, use real car images with visible license plates.")
