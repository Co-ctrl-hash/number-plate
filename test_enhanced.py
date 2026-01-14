"""
Enhanced test with image upscaling for better detection
"""
import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

from app.utils.detector import PlateDetector
from app.utils.ocr import OCRReader
import cv2

print("=" * 60)
print("TESTING WITH IMAGE ENHANCEMENT")
print("=" * 60)

image_path = "uploaded_car.jpg"

# Initialize
print("\n[1] Initializing...")
detector = PlateDetector()
ocr_reader = OCRReader()

# Read and enhance image
print("\n[2] Loading and enhancing image...")
image = cv2.imread(image_path)
h, w = image.shape[:2]
print(f"   Original size: {w}x{h} pixels")

# Upscale for better detection
scale_factor = 3
new_w, new_h = w * scale_factor, h * scale_factor
upscaled = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
print(f"   Upscaled to: {new_w}x{new_h} pixels")

# Save upscaled version
enhanced_path = "uploaded_car_enhanced.jpg"
cv2.imwrite(enhanced_path, upscaled)
print(f"   Saved: {enhanced_path}")

# Detect on enhanced image
print("\n[3] Detecting license plates...")
detections, _ = detector.detect_plates(enhanced_path)
print(f"✓ Detected: {len(detections)} plate(s)")

if len(detections) == 0:
    print("\n⚠️  Still no detection. Image may be too cropped or unclear.")
    exit(0)

# Extract text
print("\n[4] Extracting text...")
for i, detection in enumerate(detections, 1):
    x1, y1, x2, y2 = detection['bbox']
    confidence = detection['confidence']
    
    print(f"\n  Plate #{i}:")
    print(f"    Detection confidence: {confidence:.1%}")
    
    # Get plate crop
    plate_img = detection['plate_image']
    
    # Try to enhance plate image
    plate_gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
    
    # Apply CLAHE for better contrast
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    enhanced_plate = clahe.apply(plate_gray)
    
    # Convert back to BGR for OCR
    enhanced_plate_bgr = cv2.cvtColor(enhanced_plate, cv2.COLOR_GRAY2BGR)
    
    # Save enhanced plate
    cv2.imwrite(f"plate_enhanced_{i}.jpg", enhanced_plate_bgr)
    
    # Try OCR on enhanced plate
    plate_text = ocr_reader.extract_text(enhanced_plate_bgr)
    
    print(f"    Extracted: '{plate_text}'")
    print(f"    Expected:  'MH20DY2366'")
    
    # Check similarity
    if plate_text:
        # Remove spaces for comparison
        extracted_clean = plate_text.replace(' ', '')
        expected_clean = 'MH20DY2366'
        
        if extracted_clean == expected_clean:
            print(f"    ✓ EXACT MATCH!")
        else:
            print(f"    ⚠️  Partial match: {extracted_clean}")

# Save result
annotated = detector.draw_detections(upscaled, detections)
cv2.imwrite("result_final.jpg", annotated)

print("\n" + "=" * 60)
print("RESULTS")
print("=" * 60)
print("\nExpected plate: MH20DY2366")
print("Image quality: Low resolution (269x148px)")
print("Enhancement: 3x upscaling applied")
print("\nNote: Small/low-res images may have OCR accuracy issues.")
print("For production, use images with at least 640px width.")
print("\nFiles created:")
print("  - result_final.jpg (annotated)")
print("  - uploaded_car_enhanced.jpg (upscaled)")
print("  - plate_enhanced_1.jpg (cropped plate)")
