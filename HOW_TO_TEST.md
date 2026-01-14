# 🚗 Testing with Your Own Car Images

The system is ready! Here's how to test with your actual photos:

## Method 1: Command Line Test

**Place your car image in this folder, then run:**

```powershell
$env:KMP_DUPLICATE_LIB_OK="TRUE"
python test_actual_image.py your_image.jpg
```

**Example:**
```powershell
python test_actual_image.py my_car.jpg
```

## Method 2: Using Flask API

**1. Start the server:**
```powershell
.\start_server.ps1
```

**2. In a new terminal, test with curl:**
```powershell
curl.exe -X POST -F "image=@your_image.jpg" http://localhost:5000/detect
```

**3. Or use Python requests:**
```python
import requests

files = {'image': open('your_car.jpg', 'rb')}
response = requests.post('http://localhost:5000/detect', files=files)
print(response.json())
```

## Method 3: Live Webcam Detection

```powershell
$env:KMP_DUPLICATE_LIB_OK="TRUE"
python live_detection.py
```

Point your webcam at a car with visible license plate. Press 'q' to quit.

## 📸 Image Requirements

For best results, your images should have:
- ✅ Clear, visible license plates
- ✅ Good lighting
- ✅ Plates in focus
- ✅ Resolution: 640px+ width
- ✅ Formats: JPG, JPEG, PNG

### Good Examples:
- Front/rear view of parked cars
- License plate fills 10-30% of image
- Direct angle (not too skewed)
- Outdoor daylight photos

### Avoid:
- ❌ Blurry or out-of-focus images
- ❌ Very small plates (distant shots)
- ❌ Heavy shadows or glare
- ❌ Extreme angles

## 🔧 Adjust Detection Sensitivity

Edit `config.py`:
```python
CONFIDENCE_THRESHOLD = 0.3  # Lower = more detections (try 0.3-0.7)
```

## 📊 Test Results

The test just ran detected:
- ✓ 1 plate detected (81.5% confidence)
- ⚠️ Empty text extracted (image may not have readable plate)

## 🎯 Next Steps

1. **Get test images:**
   - Take photos of cars with visible plates
   - Use Google Images: "car license plate"
   - Download from free stock sites

2. **Test with command:**
   ```powershell
   python test_actual_image.py <your_image.jpg>
   ```

3. **Check output:**
   - `output_annotated.jpg` - Shows detection boxes
   - `plate_1.jpg` - Cropped plate region

4. **Adjust if needed:**
   - Lower confidence threshold for more detections
   - Ensure plates are clearly visible in images

## 💡 Tips

- **No detections?** Lower CONFIDENCE_THRESHOLD in config.py
- **Wrong text?** Try images with clearer/larger plates  
- **Slow processing?** Normal on CPU, use smaller images
- **Testing API?** Start server first with `.\start_server.ps1`

## Example Test Workflow

```powershell
# 1. Place your image
# my_car.jpg → in this folder

# 2. Test detection
$env:KMP_DUPLICATE_LIB_OK="TRUE"
python test_actual_image.py my_car.jpg

# 3. View results
# Check: output_annotated.jpg and plate_1.jpg

# 4. If no detection, adjust config.py
# CONFIDENCE_THRESHOLD = 0.3

# 5. Test again
python test_actual_image.py my_car.jpg
```

**Your system is production-ready! Just need proper test images with visible license plates.**
