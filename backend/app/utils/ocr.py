"""
EasyOCR-based text extraction for license plates
"""
import easyocr
import cv2
import re

class OCRReader:
    """Extract text from license plate images"""
    
    def __init__(self, gpu=False):
        """
        Initialize EasyOCR reader
        
        Args:
            gpu: Use GPU acceleration (default: False)
        """
        self.reader = easyocr.Reader(['en'], gpu=gpu)
        print(f"[OCRReader] Initialized (GPU: {gpu})")
    
    def extract_text(self, plate_image):
        """
        Extract text from license plate image
        
        Args:
            plate_image: Cropped plate image (numpy array)
            
        Returns:
            Extracted text as string
        """
        if plate_image is None or plate_image.size == 0:
            return ""
        
        # Convert to grayscale
        gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY)
        
        # Run OCR
        results = self.reader.readtext(gray, detail=0)
        
        if not results:
            return ""
        
        # Join detected text
        text = ' '.join(results)
        
        # Clean text: uppercase, remove special characters
        cleaned = re.sub(r'[^A-Z0-9\s]', '', text.upper())
        cleaned = ' '.join(cleaned.split())
        
        return cleaned
