"""Flask application entry point"""
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

from dotenv import load_dotenv
load_dotenv()

from backend.app import create_app

app = create_app()

if __name__ == '__main__':
    print("=" * 50)
    print("Starting Number Plate Detection API")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)
