from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017/")
DB_NAME = os.getenv("MONGODB_DB", "ai_ticket_db")

print(f"[DEBUG] Environment loaded. MONGODB_URL: {MONGODB_URL}")

client = MongoClient(MONGODB_URL)
db = client[DB_NAME]

print(f"[MongoDB] Connected to: {MONGODB_URL}, Database: {DB_NAME}")

# Test connection
try:
    # Ping the database to ensure connection is working
    client.admin.command('ping')
    print("[MongoDB] Connection test successful!")
    
    # List existing collections
    collections = db.list_collection_names()
    print(f"[MongoDB] Existing collections: {collections}")
    
    # Test users collection specifically
    users_count = db["users"].count_documents({})
    print(f"[MongoDB] Users collection document count: {users_count}")
    
except Exception as e:
    print(f"[MongoDB] Connection test failed: {e}")

# Usage: db["collection_name"]
