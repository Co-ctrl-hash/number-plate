import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Paths
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
MODEL_FOLDER = os.path.join(BASE_DIR, 'models')

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(MODEL_FOLDER, exist_ok=True)

# Model configuration
# Options: yolov8n.pt (nano, fastest), yolov8s.pt (small), yolov8m.pt (medium), 
#          yolov8l.pt (large), yolov8x.pt (extra large, best accuracy)
YOLO_MODEL = 'yolov8n.pt'  # Will be downloaded automatically
CONFIDENCE_THRESHOLD = 0.25

# Image quality requirements
MIN_IMAGE_WIDTH = 640
MIN_IMAGE_HEIGHT = 480
MAX_FILE_SIZE_MB = 10

# Processing options
AUTO_ENHANCE_IMAGES = True  # Automatically enhance low-quality images
DENOISE_PLATES = True       # Apply denoising to plate crops
