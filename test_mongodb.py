from dotenv import load_dotenv
from pymongo import MongoClient
import os

# Load environment variables from .env file
load_dotenv()

# Get MongoDB URL from environment variable
mongodb_url = os.getenv("MONGODB_URL")

print(f"Connecting to MongoDB Atlas with URL: {mongodb_url}")

# Connect to MongoDB
client = MongoClient(mongodb_url)

# Check connection
try:
    # The ismaster command is cheap and does not require auth
    client.admin.command('ismaster')
    print("MongoDB Atlas connection successful!")
    
    # Print databases
    print("Available databases:")
    for db_name in client.list_database_names():
        print(f"- {db_name}")
    
    # Create your application database if it doesn't exist
    # (In MongoDB, databases and collections are created automatically when referenced)
    db = client["plagiarism_detection"]
    
    # Create collections if they don't exist
    db.documents.insert_one({"_id": "test", "title": "Test Document"})
    db.documents.delete_one({"_id": "test"})
    
    print("Created and verified collections in plagiarism_detection database")
    print("\nCollections in plagiarism_detection database:")
    for collection in db.list_collection_names():
        print(f"- {collection}")
        
except Exception as e:
    print(f"MongoDB connection failed: {e}")
finally:
    client.close()
