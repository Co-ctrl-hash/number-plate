"""
Interactive image testing script
"""
import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import glob

print("=" * 60)
print("IMAGE SELECTION FOR TESTING")
print("=" * 60)

# Find all image files in current directory
image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.JPG', '*.JPEG', '*.PNG']
images = []
for ext in image_extensions:
    images.extend(glob.glob(ext))

# Filter out generated files
exclude = ['output_', 'plate_', 'test_car', 'detected_plate_']
images = [img for img in images if not any(ex in img for ex in exclude)]

if not images:
    print("\n❌ No images found in current directory")
    print("\nPlease:")
    print("  1. Place your car image in this folder")
    print("  2. Supported formats: jpg, jpeg, png")
    print("  3. Run this script again")
    print("\nExample:")
    print("  - Copy: car_photo.jpg → C:\\Users\\HP\\number-plate-detection\\")
    print("  - Run: python select_and_test.py")
    input("\nPress Enter to exit...")
    exit(0)

print(f"\nFound {len(images)} image(s):\n")
for i, img in enumerate(images, 1):
    size = os.path.getsize(img) / 1024  # KB
    print(f"  [{i}] {img} ({size:.1f} KB)")

print("\n" + "-" * 60)
choice = input("\nEnter image number to test (or 'q' to quit): ").strip()

if choice.lower() == 'q':
    print("Exiting...")
    exit(0)

try:
    idx = int(choice) - 1
    if idx < 0 or idx >= len(images):
        print(f"Invalid choice. Please enter 1-{len(images)}")
        exit(1)
    selected_image = images[idx]
except ValueError:
    print("Invalid input. Please enter a number.")
    exit(1)

print(f"\n{'=' * 60}")
print(f"TESTING: {selected_image}")
print("=" * 60)

# Now run the detection
from app.utils.detector import PlateDetector
from app.utils.ocr import OCRReader
import cv2

# Initialize
print("\n[1] Initializing detector and OCR...")
detector = PlateDetector()
ocr_reader = OCRReader()
print("✓ Ready")

# Read image
print(f"\n[2] Loading image: {selected_image}")
image = cv2.imread(selected_image)
if image is None:
    print(f"✗ Could not read image")
    exit(1)
h, w = image.shape[:2]
print(f"✓ Loaded: {w}x{h} pixels")

# Detect
print("\n[3] Detecting license plates...")
print("    (This may take 10-30 seconds on CPU...)")
detections, original_image = detector.detect_plates(selected_image)
print(f"✓ Found {len(detections)} plate(s)")

if len(detections) == 0:
    print("\n" + "=" * 60)
    print("⚠️  NO PLATES DETECTED")
    print("=" * 60)
    print("\nPossible reasons:")
    print("  • License plate not clearly visible")
    print("  • Plate too small in the image")
    print("  • Image quality/lighting issues")
    print("  • Detection threshold too high")
    print("\nTry:")
    print("  1. Use image with larger, clearer plate")
    print("  2. Edit config.py: CONFIDENCE_THRESHOLD = 0.3")
    print("  3. Run this script again")
    exit(0)

# Extract text
print("\n[4] Extracting text from plates...")
results = []
for i, detection in enumerate(detections, 1):
    x1, y1, x2, y2 = detection['bbox']
    confidence = detection['confidence']
    
    print(f"\n  Plate #{i}:")
    print(f"    Location: x={x1}, y={y1}, width={x2-x1}, height={y2-y1}")
    print(f"    Detection confidence: {confidence:.1%}")
    
    # OCR
    plate_text = ocr_reader.extract_text(detection['plate_image'])
    print(f"    Extracted text: '{plate_text}'")
    
    if not plate_text:
        print(f"    ⚠️  No text extracted (plate may not be readable)")
    
    results.append({
        'number': i,
        'bbox': [x1, y1, x2, y2],
        'confidence': confidence,
        'text': plate_text
    })
    
    # Save cropped plate
    plate_file = f"detected_plate_{i}.jpg"
    cv2.imwrite(plate_file, detection['plate_image'])
    print(f"    Saved crop: {plate_file}")

# Save annotated image
print("\n[5] Creating annotated output...")
plate_texts = [r['text'] for r in results]
annotated = detector.draw_detections(original_image, detections, plate_texts)
output_file = "output_annotated.jpg"
cv2.imwrite(output_file, annotated)
print(f"✓ Saved: {output_file}")

# Final summary
print("\n" + "=" * 60)
print("✅ DETECTION COMPLETE")
print("=" * 60)
print(f"\nImage tested: {selected_image}")
print(f"Plates found: {len(results)}")

if results:
    print("\nResults:")
    for r in results:
        if r['text']:
            print(f"  • Plate #{r['number']}: '{r['text']}' ({r['confidence']:.1%})")
        else:
            print(f"  • Plate #{r['number']}: [No text] ({r['confidence']:.1%})")
    
    print(f"\nOutput files:")
    print(f"  • {output_file} - Image with bounding boxes")
    for i in range(len(results)):
        print(f"  • detected_plate_{i+1}.jpg - Cropped plate")
    
    print("\n👉 Open output_annotated.jpg to see the detection!")

input("\nPress Enter to exit...")
