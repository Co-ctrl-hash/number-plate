from flask import Blueprint, jsonify, current_app, request
from werkzeug.utils import secure_filename
import os
import cv2
from backend.app.utils.detector import PlateDetector
from backend.app.utils.ocr import OCRReader
from backend.app.database import save_detection, get_recent_detections, delete_detection, update_detection

api_bp = Blueprint('api', __name__)

# Initialize detector and OCR (once at startup)
detector = None
ocr_reader = None

def init_models():
    """Initialize detection models"""
    global detector, ocr_reader
    if detector is None:
        model_path = os.path.join(current_app.config['MODEL_PATH'], current_app.config['YOLO_MODEL'])
        detector = PlateDetector(model_path, current_app.config['CONFIDENCE_THRESHOLD'])
    if ocr_reader is None:
        ocr_reader = OCRReader(gpu=False)

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok'}), 200

@api_bp.route('/upload-image', methods=['POST'])
def upload_image():
    """
    Upload image and detect number plates
    
    Expects:
        - multipart/form-data with 'image' field
        
    Returns:
        - JSON with detected plate texts
    """
    # Check if file present
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Validate file extension
    allowed = current_app.config['ALLOWED_EXTENSIONS']
    if not ('.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed):
        return jsonify({'error': 'Invalid file type'}), 400
    
    try:
        # Initialize models if needed
        init_models()
        
        # Save uploaded file
        import uuid
        filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Read image with OpenCV
        image = cv2.imread(filepath)
        
        if image is None:
            os.remove(filepath)
            return jsonify({'error': 'Invalid image file'}), 400
        
        # Run detection
        detections = detector.detect(image)
        
        # Extract text from each detected plate
        plates = []
        for detection in detections:
            text = ocr_reader.extract_text(detection['plate_image'])
            if text:  # Only add non-empty results
                plates.append(text)
                # Save to database with image path
                save_detection(text, source='image', image_path=filename)
        
        # Keep uploaded file (don't delete)
        # os.remove(filepath)
        
        return jsonify({'plates': plates}), 200
        
    except Exception as e:
        # Clean up on error
        if os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'error': str(e)}), 500

@api_bp.route('/detections', methods=['GET'])
def get_detections():
    """
    Fetch recent detections from database
    
    Returns:
        - JSON list of recent detections
    """
    try:
        detections = get_recent_detections(limit=10)
        return jsonify({'detections': detections}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/detections/<detection_id>', methods=['DELETE'])
def delete_detection_endpoint(detection_id):
    """
    Delete detection by ID
    
    Args:
        detection_id: MongoDB ObjectId as string
        
    Returns:
        - JSON success message
    """
    try:
        success = delete_detection(detection_id)
        if success:
            return jsonify({'message': 'Detection deleted successfully'}), 200
        else:
            return jsonify({'error': 'Detection not found or already deleted'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/detections/<detection_id>/image', methods=['PUT'])
def update_detection_image(detection_id):
    """
    Update detection image and re-run detection
    
    Args:
        detection_id: MongoDB ObjectId as string
        
    Expects:
        - multipart/form-data with 'image' field
        
    Returns:
        - JSON success message with new plate number
    """
    # Check if file present
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Validate file extension
    allowed = current_app.config['ALLOWED_EXTENSIONS']
    if not ('.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed):
        return jsonify({'error': 'Invalid file type'}), 400
    
    try:
        # Initialize models if needed
        init_models()
        
        # Save new uploaded file
        import uuid
        filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Read image with OpenCV
        image = cv2.imread(filepath)
        
        if image is None:
            os.remove(filepath)
            return jsonify({'error': 'Invalid image file'}), 400
        
        # Run detection
        detections = detector.detect(image)
        
        # Extract text from first detected plate
        new_plate_text = None
        if detections:
            for detection in detections:
                text = ocr_reader.extract_text(detection['plate_image'])
                if text:
                    new_plate_text = text
                    break
        
        if not new_plate_text:
            os.remove(filepath)
            return jsonify({'error': 'No plate detected in new image'}), 400
        
        # Update database
        success = update_detection(detection_id, new_plate_text, filename)
        
        if success:
            return jsonify({
                'message': 'Detection updated successfully',
                'plate_number': new_plate_text
            }), 200
        else:
            os.remove(filepath)
            return jsonify({'error': 'Failed to update detection'}), 500
            
    except Exception as e:
        if 'filepath' in locals() and os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'error': str(e)}), 500
