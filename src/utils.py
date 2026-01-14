"""
Image preprocessing and utility functions for number plate detection
"""
import cv2
import numpy as np
from PIL import Image


def preprocess_image(image, target_size=None):
    """
    Preprocess image for better detection
    
    Args:
        image: Input image (numpy array or PIL Image)
        target_size: Optional tuple (width, height) to resize image
    
    Returns:
        Preprocessed image as numpy array
    """
    # Convert PIL to numpy if needed
    if isinstance(image, Image.Image):
        image = np.array(image)
    
    # Convert to BGR if RGB
    if len(image.shape) == 3 and image.shape[2] == 3:
        if image.dtype == np.uint8:
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    
    # Resize if target size specified
    if target_size:
        image = cv2.resize(image, target_size)
    
    # Enhance image quality
    image = enhance_image(image)
    
    return image


def enhance_image(image):
    """
    Enhance image contrast and brightness
    
    Args:
        image: Input image as numpy array
    
    Returns:
        Enhanced image
    """
    # Convert to LAB color space
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    
    # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    
    # Merge channels
    enhanced = cv2.merge([l, a, b])
    enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
    
    return enhanced


def draw_bounding_box(image, bbox, label=None, confidence=None, color=(0, 255, 0), thickness=2):
    """
    Draw bounding box on image
    
    Args:
        image: Input image
        bbox: Bounding box coordinates [x1, y1, x2, y2]
        label: Optional text label
        confidence: Optional confidence score
        color: Box color in BGR
        thickness: Line thickness
    
    Returns:
        Image with bounding box drawn
    """
    x1, y1, x2, y2 = map(int, bbox)
    
    # Draw rectangle
    cv2.rectangle(image, (x1, y1), (x2, y2), color, thickness)
    
    # Add label if provided
    if label:
        text = f"{label}"
        if confidence:
            text += f" {confidence:.2f}"
        
        # Get text size for background
        (text_width, text_height), baseline = cv2.getTextSize(
            text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
        )
        
        # Draw background rectangle
        cv2.rectangle(
            image,
            (x1, y1 - text_height - 10),
            (x1 + text_width, y1),
            color,
            -1
        )
        
        # Draw text
        cv2.putText(
            image,
            text,
            (x1, y1 - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )
    
    return image


def crop_plate(image, bbox, padding=5):
    """
    Crop plate region from image with optional padding
    
    Args:
        image: Input image
        bbox: Bounding box coordinates [x1, y1, x2, y2]
        padding: Pixels to add around bbox
    
    Returns:
        Cropped plate image
    """
    x1, y1, x2, y2 = map(int, bbox)
    h, w = image.shape[:2]
    
    # Add padding
    x1 = max(0, x1 - padding)
    y1 = max(0, y1 - padding)
    x2 = min(w, x2 + padding)
    y2 = min(h, y2 + padding)
    
    return image[y1:y2, x1:x2]


def save_image(image, path):
    """
    Save image to file
    
    Args:
        image: Image to save
        path: Output file path
    """
    cv2.imwrite(path, image)


def load_image(path):
    """
    Load image from file
    
    Args:
        path: Image file path
    
    Returns:
        Image as numpy array
    """
    return cv2.imread(path)
