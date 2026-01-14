"""
Number Plate Detection - Core ML Module
"""

from src.detector import PlateDetector
from src.ocr import OCRReader
from src.utils import preprocess_image, enhance_image, draw_bounding_box, crop_plate

__all__ = [
    'PlateDetector',
    'OCRReader',
    'preprocess_image',
    'enhance_image',
    'draw_bounding_box',
    'crop_plate'
]
