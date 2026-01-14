from flask import Flask
from flask_cors import CORS
from backend.config import Config
from backend.app.database import connect_db

def create_app():
    """Application factory - API only, no static files"""
    app = Flask(__name__)

    # Load configuration
    app.config.from_object(Config)
    Config.init_app()

    # Enable CORS
    CORS(app)

    # Connect to MongoDB
    connect_db()

    # Register API routes
    from backend.app.routes import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')

    return app
