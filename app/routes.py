from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename
import os
from config import UPLOAD_FOLDER, AUTO_ENHANCE_IMAGES
from app.utils.detector import PlateDetector
from app.utils.ocr import OCRReader
from app.utils.image_validator import ImageValidator

api_bp = Blueprint('api', __name__)

# Initialize models once on startup
detector = PlateDetector()
ocr_reader = OCRReader()
validator = ImageValidator()

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    """Check if file has valid extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'number-plate-detection-api',
        'version': '1.0.0'
    }), 200

@api_bp.route('/detect', methods=['POST'])
def detect_plate():
    """
    Detect and extract text from license plates in image
    
    Request: multipart/form-data with 'image' field
    Response: JSON with detected plates and quality info
    """
    # Validate request has file
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: png, jpg, jpeg'}), 400
    
    filepath = None
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Validate image quality
        is_valid, message, image = validator.validate(filepath)
        quality_score = validator.get_quality_score(image) if image is not None else None
        
        if not is_valid:
            os.remove(filepath)
            return jsonify({
                'success': False,
                'error': message,
                'quality_score': quality_score
            }), 400
        
        # Auto-enhance if enabled and quality is low
        if AUTO_ENHANCE_IMAGES and quality_score and quality_score['score'] < 70:
            import cv2
            enhanced = validator.enhance(image)
            cv2.imwrite(filepath, enhanced)
        
        # Detect plates
        detections, _ = detector.detect_plates(filepath)
        
        # Extract text from each plate
        results = []
        for detection in detections:
            plate_text = ocr_reader.extract_text(detection['plate_image'], enhance=True)
            
            results.append({
                'bbox': detection['bbox'],
                'confidence': detection['confidence'],
                'text': plate_text
            })
        
        # Clean up
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'count': len(results),
            'plates': results,
            'image_quality': quality_score
        }), 200
        
    except Exception as e:
        # Error handling with cleanup
        if filepath and os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
