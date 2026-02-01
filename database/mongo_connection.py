# database/mongo_connection.py
from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

def get_mongo_client():
    """Get MongoDB client connection"""
    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    return MongoClient(mongo_uri)

def save_message_mongo(conversation_id, sender, message, metadata=None):
    """Save message to MongoDB with metadata"""
    try:
        client = get_mongo_client()
        db = client.chatbot
        messages_collection = db.messages
        
        if conversation_id is None:
            # Create new conversation
            conversation_id = f"conv_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        message_data = {
            "conversation_id": conversation_id,
            "sender": sender,
            "message": message,
            "timestamp": datetime.now(),
            "metadata": metadata or {}
        }
        
        result = messages_collection.insert_one(message_data)
        print(f"✅ Message saved to MongoDB: {conversation_id}")
        
        return conversation_id
        
    except Exception as e:
        print(f"❌ Error saving to MongoDB: {e}")
        return f"error_conv_{datetime.now().strftime('%H%M%S')}"

def get_conversation(conversation_id):
    """Retrieve entire conversation from MongoDB"""
    try:
        client = get_mongo_client()
        db = client.chatbot
        messages_collection = db.messages
        
        messages = list(messages_collection.find(
            {"conversation_id": conversation_id}
        ).sort("timestamp", 1))
        
        return messages
    except Exception as e:
        print(f"❌ Error retrieving conversation: {e}")
        return []

def get_sales_analytics(conversation_id=None):
    """Get analytics for sales managers"""
    try:
        client = get_mongo_client()
        db = client.chatbot
        messages_collection = db.messages
        
        pipeline = []
        
        if conversation_id:
            pipeline.append({"$match": {"conversation_id": conversation_id}})
        
        pipeline.extend([
            {"$match": {"sender": "user", "metadata.genuineness_score": {"$exists": True}}},
            {"$group": {
                "_id": "$conversation_id",
                "avg_genuineness": {"$avg": "$metadata.genuineness_score"},
                "max_genuineness": {"$max": "$metadata.genuineness_score"},
                "message_count": {"$sum": 1},
                "last_stage": {"$last": "$metadata.stage"},
                "last_intent": {"$last": "$metadata.intent"},
                "last_timestamp": {"$last": "$timestamp"}
            }}
        ])
        
        analytics = list(messages_collection.aggregate(pipeline))
        return analytics
        
    except Exception as e:
        print(f"❌ Error getting analytics: {e}")
        return []