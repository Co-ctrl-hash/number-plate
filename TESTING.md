# TESTING GUIDE

## ✅ System Verified

All components tested and working:
- ✓ YOLO detector initialized
- ✓ EasyOCR working
- ✓ Flask API imports successful
- ✓ Dependencies installed

## 🚀 Quick Start

### 1. Start the Server

**Option A - PowerShell script:**
```powershell
.\start_server.ps1
```

**Option B - Manual:**
```powershell
$env:KMP_DUPLICATE_LIB_OK="TRUE"
python app.py
```

Server will run on: `http://localhost:5000`

### 2. Test Health Check

**Using curl:**
```bash
curl http://localhost:5000/health
```

**Using browser:**
Open `http://localhost:5000/health`

**Expected response:**
```json
{
  "status": "healthy",
  "service": "number-plate-detection-api",
  "version": "1.0.0"
}
```

### 3. Test Detection with Image

**Using curl:**
```bash
curl -X POST -F "image=@path/to/car_image.jpg" http://localhost:5000/detect
```

**Using Python:**
```python
import requests

files = {'image': open('car_image.jpg', 'rb')}
response = requests.post('http://localhost:5000/detect', files=files)
print(response.json())
```

**Using PowerShell:**
```powershell
$filePath = "car_image.jpg"
curl.exe -X POST -F "image=@$filePath" http://localhost:5000/detect
```

**Expected response:**
```json
{
  "success": true,
  "count": 1,
  "plates": [
    {
      "bbox": [120, 200, 350, 280],
      "confidence": 0.95,
      "text": "ABC1234"
    }
  ]
}
```

## 🧪 Run Tests

### System Test (verify all components):
```bash
python test_system.py
```

### API Test (requires server running):
```bash
python test_api.py
```

## 📷 Test Real-Time Detection

```bash
python live_detection.py
```

Press 'q' to quit the live feed.

## ⚠️ Important Notes

1. **Test Images**: Use real car photos with visible license plates
2. **YOLO Model**: First run downloads yolov8n.pt (~6MB)
3. **Performance**: CPU mode is slower, GPU recommended for production
4. **Image Formats**: Supports jpg, jpeg, png

## 🐛 Troubleshooting

**Server won't start:**
- Make sure port 5000 is not in use
- Run: `$env:KMP_DUPLICATE_LIB_OK="TRUE"` before starting

**No plates detected:**
- Ensure image has clear, visible license plates
- Try adjusting confidence threshold in config.py

**Slow processing:**
- Normal on CPU, consider using GPU
- Reduce image size before uploading

## 📊 Next Steps After Testing

Once testing is complete:

1. **Prepare real test images** with license plates
2. **Adjust config.py** if needed (confidence threshold)
3. **Deploy** using Docker:
   ```bash
   docker-compose up -d
   ```

## 🔧 Configuration

Edit `config.py`:
```python
CONFIDENCE_THRESHOLD = 0.5  # Adjust detection sensitivity
```

Lower value = more detections (less precise)
Higher value = fewer detections (more precise)
