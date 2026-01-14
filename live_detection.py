import cv2
import os
import sys
from app.utils.detector import PlateDetector
from app.utils.ocr import OCRReader

class LivePlateDetector:
    """
    Real-time license plate detection using webcam
    """
    
    def __init__(self, camera_id=0, skip_frames=3):
        """
        Initialize live detector
        
        Args:
            camera_id: Webcam device ID (default: 0)
            skip_frames: Process every Nth frame for performance
        """
        self.camera_id = camera_id
        self.skip_frames = skip_frames
        self.detector = PlateDetector()
        self.ocr_reader = OCRReader()
        self.frame_count = 0
        
        print(f"[LiveDetector] Initialized (camera: {camera_id}, skip_frames: {skip_frames})")
    
    def start(self):
        """Start live detection from webcam"""
        
        # Open camera
        cap = cv2.VideoCapture(self.camera_id)
        
        if not cap.isOpened():
            print(f"Error: Could not open camera {self.camera_id}")
            return
        
        print("Starting live detection...")
        print("Press 'q' to quit")
        
        temp_frame_path = "temp_live_frame.jpg"
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("Error: Failed to read frame")
                break
            
            # Process every Nth frame
            if self.frame_count % self.skip_frames == 0:
                # Save frame temporarily
                cv2.imwrite(temp_frame_path, frame)
                
                try:
                    # Detect plates
                    detections, _ = self.detector.detect_plates(temp_frame_path)
                    
                    # Draw detections and extract text
                    for detection in detections:
                        x1, y1, x2, y2 = detection['bbox']
                        confidence = detection['confidence']
                        
                        # Extract text
                        plate_text = self.ocr_reader.extract_text(detection['plate_image'])
                        
                        # Draw bounding box
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        
                        # Draw label background
                        label = f"{plate_text} ({confidence:.2f})"
                        (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                        cv2.rectangle(frame, (x1, y1 - text_h - 10), (x1 + text_w, y1), (0, 255, 0), -1)
                        
                        # Draw text
                        cv2.putText(frame, label, (x1, y1 - 5),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
                        
                        # Print to console
                        print(f"Detected: {plate_text} (confidence: {confidence:.2f})")
                
                except Exception as e:
                    print(f"Detection error: {e}")
                
                # Clean up temp file
                if os.path.exists(temp_frame_path):
                    os.remove(temp_frame_path)
            
            # Display frame
            cv2.imshow('License Plate Detection', frame)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("Stopping...")
                break
            
            self.frame_count += 1
        
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        
        if os.path.exists(temp_frame_path):
            os.remove(temp_frame_path)
        
        print(f"Processed {self.frame_count} frames")

def main():
    """Run live detection"""
    # Parse command line arguments
    camera_id = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    skip_frames = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    
    # Start detector
    detector = LivePlateDetector(camera_id=camera_id, skip_frames=skip_frames)
    detector.start()

if __name__ == '__main__':
    main()
