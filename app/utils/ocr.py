import easyocr
import cv2
import re
import numpy as np

class OCRReader:
    """
    EasyOCR-based text extraction for license plates
    """
    
    def __init__(self, gpu=False):
        """
        Initialize EasyOCR reader
        
        Args:
            gpu: Use GPU acceleration (default: False)
        """
        self.reader = easyocr.Reader(['en'], gpu=gpu)
        print(f"[OCRReader] Initialized (GPU: {gpu})")
    
    def preprocess_plate(self, plate_image):
        """
        Advanced preprocessing for better OCR accuracy
        
        Args:
            plate_image: Cropped license plate image
            
        Returns:
            Preprocessed image
        """
        if plate_image is None or plate_image.size == 0:
            return None
        
        # Convert to grayscale
        gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY)
        
        # Apply bilateral filter for noise reduction
        denoised = cv2.bilateralFilter(gray, 11, 17, 17)
        
        # Enhance contrast with CLAHE
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(denoised)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Morphological operations to clean up
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        return cleaned
    
    def extract_text(self, plate_image, enhance=True):
        """
        Extract and clean text from plate image
        
        Args:
            plate_image: Cropped license plate image (numpy array)
            enhance: Apply preprocessing (default: True)
            
        Returns:
            Cleaned text string
        """
        if plate_image is None or plate_image.size == 0:
            return ""
        
        # Try with preprocessing first
        if enhance:
            processed = self.preprocess_plate(plate_image)
            if processed is not None:
                # Convert back to BGR for EasyOCR
                processed_bgr = cv2.cvtColor(processed, cv2.COLOR_GRAY2BGR)
                results = self.reader.readtext(processed_bgr, detail=0)
                if results:
                    text = ' '.join(results)
                    cleaned = self._clean_text(text)
                    if cleaned:
                        return cleaned
        
        # Fallback: try with original grayscale
        gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY)
        results = self.reader.readtext(gray, detail=0)
        
        if not results:
            return ""
        
        # Join all detected text
        full_text = ' '.join(results)
        
        # Clean and return
        return self._clean_text(full_text)
    
    def _clean_text(self, text):
        """
        Clean and format extracted text
        
        Args:
            text: Raw OCR text
            
        Returns:
            Cleaned text
        """
        # Uppercase
        text = text.upper()
        
        # Remove special chars, keep alphanumeric + spaces
        cleaned = re.sub(r'[^A-Z0-9\s]', '', text)
        
        # Remove extra spaces
        cleaned = ' '.join(cleaned.split())
        
        return cleaned
