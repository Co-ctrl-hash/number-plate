from flask import Flask
from app.routes import api_bp

app = Flask(__name__)

# Register blueprints
app.register_blueprint(api_bp)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
