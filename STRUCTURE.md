# Project Folder Structure

```
number-plate-detection/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── routes.py           # API endpoints
│   │   ├── models.py           # MongoDB schemas
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── detector.py     # YOLO detection (existing)
│   │       ├── ocr.py          # EasyOCR (existing)
│   │       └── video_processor.py  # Video handling
│   ├── app.py                  # Flask entry point
│   ├── config.py               # Configuration
│   └── requirements.txt        # Python dependencies
│
├── frontend/
│   ├── index.html              # Main page
│   ├── css/
│   │   └── style.css           # Styling
│   └── js/
│       └── app.js              # Frontend logic
│
├── uploads/                    # Temp file storage
├── models/                     # YOLO weights
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Multi-container setup
├── .env.example                # Environment template
└── README.md                   # Setup instructions
```

This structure separates:
- Backend (Flask API)
- Frontend (HTML/CSS/JS)
- Utilities (detection, OCR)
- Deployment (Docker)
