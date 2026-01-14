"""
MongoDB database connection and operations
"""
from pymongo import MongoClient
from datetime import datetime
import os

# MongoDB connection
mongo_client = None
db = None

def connect_db():
    """Connect to MongoDB Atlas"""
    global mongo_client, db
    
    mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
    
    try:
        mongo_client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
        # Test connection
        mongo_client.admin.command('ping')
        db = mongo_client['number_plate_db']
        print("[MongoDB] Connected successfully")
        return True
    except Exception as e:
        print(f"[MongoDB] Connection failed: {e}")
        return False

def save_detection(plate_number, source="image", image_path=None):
    """
    Save detected plate to database
    
    Args:
        plate_number: Detected plate text
        source: Source type (image/video)
        image_path: Path to stored image file
        
    Returns:
        Inserted document ID or None
    """
    if db is None:
        return None
    
    try:
        detection = {
            'plate_number': plate_number,
            'source': source,
            'image_path': image_path,
            'timestamp': datetime.utcnow()
        }
        result = db.detections.insert_one(detection)
        return str(result.inserted_id)
    except Exception as e:
        print(f"[MongoDB] Save error: {e}")
        return None

def get_recent_detections(limit=10):
    """
    Fetch recent detections from database
    
    Args:
        limit: Number of records to fetch
        
    Returns:
        List of detection documents
    """
    if db is None:
        return []
    
    try:
        cursor = db.detections.find().sort('timestamp', -1).limit(limit)
        detections = []
        
        for doc in cursor:
            doc['_id'] = str(doc['_id'])
            doc['timestamp'] = doc['timestamp'].isoformat()
            detections.append(doc)
        
        return detections
    except Exception as e:
        print(f"[MongoDB] Fetch error: {e}")
        return []

def delete_detection(detection_id):
    """
    Delete detection by ID
    
    Args:
        detection_id: MongoDB ObjectId as string
        
    Returns:
        True if deleted, False otherwise
    """
    if db is None:
        return False
    
    try:
        from bson import ObjectId
        result = db.detections.delete_one({'_id': ObjectId(detection_id)})
        return result.deleted_count > 0
    except Exception as e:
        print(f"[MongoDB] Delete error: {e}")
        return False

def update_detection(detection_id, plate_number, image_path):
    """
    Update detection record
    
    Args:
        detection_id: MongoDB ObjectId as string
        plate_number: New plate text
        image_path: New image path
        
    Returns:
        True if updated, False otherwise
    """
    if db is None:
        return False
    
    try:
        from bson import ObjectId
        result = db.detections.update_one(
            {'_id': ObjectId(detection_id)},
            {'$set': {
                'plate_number': plate_number,
                'image_path': image_path,
                'timestamp': datetime.utcnow()
            }}
        )
        return result.modified_count > 0
    except Exception as e:
        print(f"[MongoDB] Update error: {e}")
        return False
