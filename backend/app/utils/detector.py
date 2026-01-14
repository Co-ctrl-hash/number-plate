"""
YOLO-based license plate detector
"""
import cv2
from ultralytics import YOLO

class PlateDetector:
    """Detect license plates using YOLO"""
    
    def __init__(self, model_path='yolov8n.pt', confidence=0.25):
        """
        Initialize YOLO detector
        
        Args:
            model_path: Path to YOLO weights file
            confidence: Detection confidence threshold
        """
        self.model = YOLO(model_path)
        self.confidence = confidence
        print(f"[PlateDetector] Model loaded: {model_path}")
    
    def detect(self, image):
        """
        Detect license plates in image
        
        Args:
            image: OpenCV image (numpy array)
            
        Returns:
            List of dicts with keys: bbox, confidence, plate_image
        """
        # Run YOLO inference
        results = self.model(image, conf=self.confidence, verbose=False)
        
        detections = []
        
        # Extract detections
        for result in results:
            boxes = result.boxes
            
            for box in boxes:
                # Get coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = float(box.conf[0])
                
                # Convert to integers and validate
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                h, w = image.shape[:2]
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(w, x2), min(h, y2)
                
                # Crop plate region
                plate_img = image[y1:y2, x1:x2]
                
                if plate_img.size > 0:
                    detections.append({
                        'bbox': [x1, y1, x2, y2],
                        'confidence': conf,
                        'plate_image': plate_img
                    })
        
        return detections
