"""
Number Plate Detection System - Main Entry Point
Flask API backend for real-time license plate detection using YOLO and EasyOCR
"""

import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

from dotenv import load_dotenv
from src.api import create_app

# Load environment variables
load_dotenv()

# Create Flask application
app = create_app()

if __name__ == '__main__':
    print("=" * 50)
    print("Starting Number Plate Detection API")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)
