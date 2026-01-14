from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from datetime import datetime

class MongoDB:
    """MongoDB connection handler"""
    
    def __init__(self, uri, db_name):
        self.uri = uri
        self.db_name = db_name
        self.client = None
        self.db = None
    
    def connect(self):
        """Connect to MongoDB"""
        try:
            self.client = MongoClient(self.uri, serverSelectionTimeoutMS=5000)
            # Test connection
            self.client.admin.command('ping')
            self.db = self.client[self.db_name]
            return True, "Connected to MongoDB"
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            return False, f"MongoDB connection failed: {str(e)}"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def test_connection(self):
        """Test MongoDB connection"""
        try:
            self.client.admin.command('ping')
            return True
        except:
            return False
    
    def save_detection(self, data):
        """Save detection result to database"""
        if not self.db:
            return None
        
        collection = self.db.detections
        data['timestamp'] = datetime.utcnow()
        result = collection.insert_one(data)
        return str(result.inserted_id)
    
    def get_recent_detections(self, limit=10):
        """Get recent detection results"""
        if not self.db:
            return []
        
        collection = self.db.detections
        results = collection.find().sort('timestamp', -1).limit(limit)
        
        detections = []
        for doc in results:
            doc['_id'] = str(doc['_id'])
            detections.append(doc)
        
        return detections
    
    def close(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
