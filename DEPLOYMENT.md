# 🚀 DEPLOYMENT GUIDE

## System Enhancements Implemented

✅ **Image Quality Validation**
- Minimum resolution check (640x480)
- Brightness validation
- Blur detection
- File size limits
- Quality scoring (0-100)

✅ **Advanced Pre-processing**
- Auto-upscaling for small images
- Noise reduction
- Contrast enhancement (CLAHE)
- Image sharpening
- Adaptive thresholding for OCR

✅ **Better Model Support**
- Configurable YOLO models (n/s/m/l/x)
- Easy model switching
- Performance vs accuracy trade-offs

✅ **Enhanced API**
- Quality score in responses
- Auto-enhancement option
- Better error messages
- Detailed validation feedback

---

## Deployment Options

### Option 1: Docker (Recommended)

**Build and run:**
```bash
docker-compose up -d
```

**Or manual:**
```bash
docker build -t number-plate-api .
docker run -p 5000:5000 number-plate-api
```

### Option 2: Local Server

**Start server:**
```powershell
.\start_server.ps1
```

**Or manual:**
```powershell
$env:KMP_DUPLICATE_LIB_OK="TRUE"
python app.py
```

### Option 3: Production WSGI

**Install Gunicorn:**
```bash
pip install gunicorn
```

**Run:**
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

---

## Configuration Options

### Model Selection (config.py)

**Faster (lower accuracy):**
```python
YOLO_MODEL = 'yolov8n.pt'  # Nano - fastest, ~6MB
```

**Balanced:**
```python
YOLO_MODEL = 'yolov8s.pt'  # Small - good balance, ~22MB
YOLO_MODEL = 'yolov8m.pt'  # Medium - better accuracy, ~52MB
```

**Best Accuracy (slower):**
```python
YOLO_MODEL = 'yolov8l.pt'  # Large - high accuracy, ~87MB
YOLO_MODEL = 'yolov8x.pt'  # Extra - best accuracy, ~136MB
```

### Detection Threshold

```python
CONFIDENCE_THRESHOLD = 0.25  # Lower = more detections
CONFIDENCE_THRESHOLD = 0.50  # Default balanced
CONFIDENCE_THRESHOLD = 0.70  # Higher = only confident detections
```

### Image Requirements

```python
MIN_IMAGE_WIDTH = 640      # Minimum width
MIN_IMAGE_HEIGHT = 480     # Minimum height
MAX_FILE_SIZE_MB = 10      # Max file size
```

### Processing Options

```python
AUTO_ENHANCE_IMAGES = True  # Auto-enhance low quality images
DENOISE_PLATES = True       # Apply denoising to plates
```

---

## API Usage

### Enhanced Response Format

```json
{
  "success": true,
  "count": 1,
  "plates": [
    {
      "bbox": [120, 200, 350, 280],
      "confidence": 0.85,
      "text": "MH20DY2366"
    }
  ],
  "image_quality": {
    "score": 75,
    "metrics": {
      "resolution": "1920x1080",
      "resolution_score": 30,
      "brightness": 145,
      "brightness_score": 28,
      "sharpness": 850,
      "sharpness_score": 17
    }
  }
}
```

### Quality Validation Errors

```json
{
  "success": false,
  "error": "Image too small: 320x240 (min: 640x480)",
  "quality_score": {
    "score": 25,
    "metrics": {...}
  }
}
```

---

## Testing with Enhancements

### Test with validation:
```powershell
python test_with_validation.py uploaded_car.jpg
```

### Test different models:
```powershell
# Edit config.py first
python test_actual_image.py your_image.jpg
```

---

## Performance Optimization

### 1. Use GPU

**Update OCR initialization:**
```python
# In app/routes.py
ocr_reader = OCRReader(gpu=True)
```

**Requires:** CUDA-capable GPU + CUDA toolkit

### 2. Adjust Workers (Gunicorn)

```bash
# More workers = handle more concurrent requests
gunicorn -w 8 -b 0.0.0.0:5000 app:app
```

### 3. Add Caching

Consider caching for repeated images (not implemented yet)

### 4. Use Smaller Images

Resize large images client-side before upload

---

## Production Checklist

- [ ] Set appropriate YOLO model (yolov8m.pt recommended)
- [ ] Adjust confidence threshold for your use case
- [ ] Configure image quality requirements
- [ ] Enable/disable auto-enhancement
- [ ] Set up HTTPS (use reverse proxy like Nginx)
- [ ] Add rate limiting
- [ ] Set up logging/monitoring
- [ ] Configure CORS if needed
- [ ] Add authentication if needed
- [ ] Test with your typical images
- [ ] Load test API endpoints
- [ ] Set up backup/failover

---

## Monitoring

### Check Logs

```bash
# View logs
tail -f logs/app_*.log
```

### Health Check

```bash
curl http://localhost:5000/health
```

---

## Troubleshooting

**Low accuracy?**
- Use larger YOLO model (yolov8m.pt or yolov8l.pt)
- Lower confidence threshold
- Ensure good image quality

**Too slow?**
- Use smaller model (yolov8n.pt)
- Enable GPU
- Reduce image size
- Disable auto-enhancement

**Memory issues?**
- Reduce max file size
- Use smaller YOLO model
- Limit concurrent requests

**No detections?**
- Check image quality score
- Lower confidence threshold
- Verify plate is visible and clear
- Try manual enhancement

---

## Next Steps

1. **Test thoroughly** with your typical use cases
2. **Tune parameters** based on results
3. **Deploy** using preferred method
4. **Monitor** performance and accuracy
5. **Iterate** based on real-world feedback

---

## Support & Improvements

**Current Capabilities:**
- ✅ Image quality validation
- ✅ Auto-enhancement
- ✅ Multiple YOLO models
- ✅ Advanced OCR preprocessing
- ✅ Quality scoring
- ✅ Production-ready API

**Potential Future Enhancements:**
- Multi-language plate support
- Video stream processing
- Result caching
- Database integration
- Web UI
- Batch processing
- Custom model training pipeline
