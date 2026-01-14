import cv2
import numpy as np
from ultralytics import YOLO
from config import YOLO_MODEL, CONFIDENCE_THRESHOLD
import os

class PlateDetector:
    """
    YOLO-based license plate detector
    
    Uses pretrained YOLOv8 model for real-time plate detection
    """
    
    def __init__(self, model_path=None, confidence=None):
        """
        Initialize YOLO model for license plate detection
        
        Args:
            model_path: Custom model path (optional, uses config default)
            confidence: Detection confidence threshold (optional, uses config default)
        """
        self.model_path = model_path or YOLO_MODEL
        self.confidence_threshold = confidence or CONFIDENCE_THRESHOLD
        
        # Load YOLO model
        self.model = YOLO(self.model_path)
        print(f"[PlateDetector] Loaded model: {self.model_path}")
    
    def detect_plates(self, image_path):
        """
        Detect license plates in an image
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Tuple: (list of detected plates, original image)
            Each plate dict contains: bbox, confidence, plate_image
        """
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not read image: {image_path}")
        
        return self._detect_from_frame(image)
    
    def detect_from_frame(self, frame):
        """
        Detect plates directly from video frame/numpy array
        
        Args:
            frame: OpenCV image (numpy array)
            
        Returns:
            Tuple: (list of detected plates, original frame)
        """
        if frame is None or frame.size == 0:
            raise ValueError("Invalid frame provided")
        
        return self._detect_from_frame(frame)
    
    def _detect_from_frame(self, image):
        """
        Internal method to detect plates from image array
        
        Args:
            image: OpenCV image (numpy array)
            
        Returns:
            Tuple: (list of detections, original image)
        """
        # Run YOLO inference
        results = self.model(image, conf=self.confidence_threshold, verbose=False)
        
        detected_plates = []
        
        # Parse results
        for result in results:
            boxes = result.boxes
            
            for box in boxes:
                # Extract bounding box coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = float(box.conf[0])
                
                # Validate coordinates
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                
                # Ensure valid crop region
                h, w = image.shape[:2]
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(w, x2), min(h, y2)
                
                # Crop plate region
                plate_img = image[y1:y2, x1:x2]
                
                # Skip invalid crops
                if plate_img.size == 0:
                    continue
                
                detected_plates.append({
                    'bbox': [x1, y1, x2, y2],
                    'confidence': confidence,
                    'plate_image': plate_img
                })
        
        return detected_plates, image
    
    def draw_detections(self, image, detections, plate_text=None):
        """
        Draw bounding boxes and labels on image
        
        Args:
            image: Original image
            detections: List of detection dictionaries
            plate_text: Optional list of plate texts corresponding to detections
            
        Returns:
            Image with drawn bounding boxes and labels
        """
        result_image = image.copy()
        
        for idx, detection in enumerate(detections):
            x1, y1, x2, y2 = detection['bbox']
            confidence = detection['confidence']
            
            # Draw rectangle (green)
            cv2.rectangle(result_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Prepare label
            if plate_text and idx < len(plate_text):
                label = f"{plate_text[idx]} ({confidence:.2f})"
            else:
                label = f"Plate: {confidence:.2f}"
            
            # Background for text
            (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(result_image, (x1, y1 - text_h - 10), 
                         (x1 + text_w, y1), (0, 255, 0), -1)
            
            # Draw text
            cv2.putText(result_image, label, (x1, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        return result_image
    
    def get_model_info(self):
        """
        Get information about loaded model
        
        Returns:
            Dict with model metadata
        """
        return {
            'model_path': self.model_path,
            'confidence_threshold': self.confidence_threshold,
            'model_type': 'YOLOv8'
        }
