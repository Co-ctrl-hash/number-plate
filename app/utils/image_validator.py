"""
Image quality validation and enhancement module
"""
import cv2
import numpy as np

class ImageValidator:
    """Validate and enhance images for better detection"""
    
    def __init__(self, min_width=640, min_height=480, max_size_mb=10):
        self.min_width = min_width
        self.min_height = min_height
        self.max_size_mb = max_size_mb
    
    def validate(self, image_path):
        """
        Validate image quality
        
        Returns:
            tuple: (is_valid, message, image)
        """
        import os
        
        # Check file size
        file_size_mb = os.path.getsize(image_path) / (1024 * 1024)
        if file_size_mb > self.max_size_mb:
            return False, f"File too large: {file_size_mb:.1f}MB (max: {self.max_size_mb}MB)", None
        
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            return False, "Cannot read image file", None
        
        # Check dimensions
        h, w = image.shape[:2]
        if w < self.min_width or h < self.min_height:
            return False, f"Image too small: {w}x{h} (min: {self.min_width}x{self.min_height})", image
        
        # Check if image is too dark
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        mean_brightness = np.mean(gray)
        if mean_brightness < 30:
            return False, "Image too dark (poor lighting)", image
        
        # Check if image is too bright/overexposed
        if mean_brightness > 225:
            return False, "Image overexposed (too bright)", image
        
        # Check blur level
        blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()
        if blur_score < 50:
            return False, f"Image too blurry (score: {blur_score:.1f})", image
        
        return True, "Image quality acceptable", image
    
    def enhance(self, image):
        """
        Enhance image quality for better detection
        
        Args:
            image: OpenCV image (numpy array)
            
        Returns:
            Enhanced image
        """
        if image is None:
            return None
        
        h, w = image.shape[:2]
        
        # Upscale if too small
        if w < self.min_width or h < self.min_height:
            scale = max(self.min_width / w, self.min_height / h)
            new_w, new_h = int(w * scale), int(h * scale)
            image = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
        
        # Apply denoising
        image = cv2.fastNlMeansDenoisingColored(image, None, 10, 10, 7, 21)
        
        # Enhance contrast
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        enhanced = cv2.merge([l, a, b])
        enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
        
        # Sharpen
        kernel = np.array([[-1,-1,-1],
                          [-1, 9,-1],
                          [-1,-1,-1]])
        enhanced = cv2.filter2D(enhanced, -1, kernel)
        
        return enhanced
    
    def get_quality_score(self, image):
        """
        Calculate image quality score (0-100)
        
        Returns:
            dict with quality metrics
        """
        if image is None:
            return {'score': 0, 'metrics': {}}
        
        h, w = image.shape[:2]
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Resolution score (0-30)
        res_score = min(30, (w / 1920) * 30)
        
        # Brightness score (0-30)
        brightness = np.mean(gray)
        brightness_score = 30 if 50 <= brightness <= 200 else max(0, 30 - abs(125 - brightness) / 4)
        
        # Sharpness score (0-40)
        blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()
        sharpness_score = min(40, blur_score / 5)
        
        total_score = res_score + brightness_score + sharpness_score
        
        return {
            'score': int(total_score),
            'metrics': {
                'resolution': f"{w}x{h}",
                'resolution_score': int(res_score),
                'brightness': int(brightness),
                'brightness_score': int(brightness_score),
                'sharpness': int(blur_score),
                'sharpness_score': int(sharpness_score)
            }
        }
