import cv2
import os
from app.utils.detector import PlateDetector
from app.utils.ocr import OCRReader

class VideoProcessor:
    def __init__(self):
        """Initialize video processor with detector and OCR"""
        self.detector = PlateDetector()
        self.ocr_reader = OCRReader()
    
    def process_video(self, video_path, output_path=None, skip_frames=2):
        """
        Process video file and detect plates in each frame
        
        Args:
            video_path: Path to input video
            output_path: Path to save annotated video (optional)
            skip_frames: Process every Nth frame for performance
            
        Returns:
            List of detection results per frame
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        # Video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Output video writer
        writer = None
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        all_results = []
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_result = {
                'frame_number': frame_count,
                'timestamp': frame_count / fps,
                'detections': []
            }
            
            # Process every Nth frame
            if frame_count % skip_frames == 0:
                # Save frame temporarily
                temp_frame_path = f"temp_frame_{frame_count}.jpg"
                cv2.imwrite(temp_frame_path, frame)
                
                # Detect plates
                detections, _ = self.detector.detect_plates(temp_frame_path)
                
                # Extract text from each plate
                for detection in detections:
                    plate_text = self.ocr_reader.extract_text(detection['plate_image'])
                    
                    frame_result['detections'].append({
                        'bbox': detection['bbox'],
                        'confidence': detection['confidence'],
                        'plate_text': plate_text
                    })
                    
                    # Draw on frame if saving video
                    if writer:
                        x1, y1, x2, y2 = detection['bbox']
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        label = f"{plate_text} ({detection['confidence']:.2f})"
                        cv2.putText(frame, label, (x1, y1 - 10),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                # Clean up temp frame
                if os.path.exists(temp_frame_path):
                    os.remove(temp_frame_path)
            
            # Write frame to output video
            if writer:
                writer.write(frame)
            
            if frame_result['detections']:
                all_results.append(frame_result)
            
            frame_count += 1
        
        cap.release()
        if writer:
            writer.release()
        
        return {
            'total_frames': total_frames,
            'processed_frames': frame_count,
            'fps': fps,
            'detections': all_results
        }
    
    def process_webcam(self, duration_seconds=10, skip_frames=2):
        """
        Process webcam feed for specified duration
        
        Args:
            duration_seconds: How long to capture
            skip_frames: Process every Nth frame
            
        Returns:
            List of detection results
        """
        cap = cv2.VideoCapture(0)  # 0 = default webcam
        
        if not cap.isOpened():
            raise ValueError("Could not access webcam")
        
        fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
        max_frames = duration_seconds * fps
        
        all_results = []
        frame_count = 0
        
        while frame_count < max_frames:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Process every Nth frame
            if frame_count % skip_frames == 0:
                temp_frame_path = f"temp_webcam_{frame_count}.jpg"
                cv2.imwrite(temp_frame_path, frame)
                
                detections, _ = self.detector.detect_plates(temp_frame_path)
                
                if detections:
                    frame_result = {
                        'frame_number': frame_count,
                        'timestamp': frame_count / fps,
                        'detections': []
                    }
                    
                    for detection in detections:
                        plate_text = self.ocr_reader.extract_text(detection['plate_image'])
                        frame_result['detections'].append({
                            'bbox': detection['bbox'],
                            'confidence': detection['confidence'],
                            'plate_text': plate_text
                        })
                    
                    all_results.append(frame_result)
                
                if os.path.exists(temp_frame_path):
                    os.remove(temp_frame_path)
            
            frame_count += 1
        
        cap.release()
        
        return {
            'duration_seconds': duration_seconds,
            'total_frames': frame_count,
            'detections': all_results
        }
