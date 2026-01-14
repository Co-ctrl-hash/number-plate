# Number Plate Detection System

Real-time license plate detection and OCR system using YOLOv8 and EasyOCR.

## Features

- 🚗 Real-time license plate detection using YOLOv8
- 📝 Text extraction using EasyOCR
- 📷 Image processing endpoint
- 🎥 Video processing endpoint
- 🔌 RESTful API with Flask
- 📊 Logging and error handling

## Installation

1. **Clone and navigate to directory:**
```bash
cd number-plate-detection
```

2. **Create virtual environment:**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Usage

### Start Server
```bash
python app.py
```
Server runs on `http://localhost:5000`

### API Endpoints

#### 1. Health Check
```bash
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "number-plate-detection-api",
  "version": "1.0.0"
}
```

#### 2. Detect from Image
```bash
POST /detect
Content-Type: multipart/form-data
Body: image=<file>
```

**Example (curl):**
```bash
curl -X POST -F "image=@car.jpg" http://localhost:5000/detect
```

**Response:**
```json
{
  "success": true,
  "plates_detected": 1,
  "results": [
    {
      "bbox": [120, 200, 350, 280],
      "detection_confidence": 0.95,
      "plate_text": "ABC 1234",
      "ocr_confidence": 0.89,
      "raw_text": "ABC 1234"
    }
  ]
}
```

#### 3. Detect from Video
```bash
POST /detect-video
Content-Type: multipart/form-data
Body: video=<file>, skip_frames=2 (optional)
```

**Example (curl):**
```bash
curl -X POST -F "video=@traffic.mp4" -F "skip_frames=3" http://localhost:5000/detect-video
```

**Response:**
```json
{
  "success": true,
  "video_info": {
    "total_frames": 300,
    "processed_frames": 300,
    "fps": 30
  },
  "total_detections": 45,
  "detections": [
    {
      "frame_number": 0,
      "timestamp": 0.0,
      "detections": [
        {
          "bbox": [120, 200, 350, 280],
          "confidence": 0.95,
          "plate_text": "XYZ 5678",
          "ocr_confidence": 0.91
        }
      ]
    }
  ]
}
```

## Configuration

Edit `config.py` to customize:
- `YOLO_MODEL`: YOLOv8 model variant (default: yolov8n.pt)
- `CONFIDENCE_THRESHOLD`: Detection threshold (default: 0.5)
- `UPLOAD_FOLDER`: Temporary file storage

## Project Structure

```
number-plate-detection/
├── app/
│   ├── routes.py              # API endpoints
│   └── utils/
│       ├── detector.py        # YOLO detection
│       ├── ocr.py             # EasyOCR text extraction
│       ├── video_processor.py # Video handling
│       └── logger.py          # Logging setup
├── models/                    # YOLO weights
├── uploads/                   # Temp uploads
├── logs/                      # Application logs
├── app.py                     # Main Flask app
├── config.py                  # Configuration
└── requirements.txt           # Dependencies
```

## Notes

- First run downloads YOLOv8 model (~6MB)
- Video processing skips frames for performance (configurable)
- All uploaded files are deleted after processing
- Logs stored in `logs/` directory

## Performance Tips

- Use `skip_frames` parameter for faster video processing
- Lower resolution images process faster
- GPU support available (set `gpu=True` in OCR reader)
