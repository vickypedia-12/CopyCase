from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import os
from typing import Optional

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DB_NAME = "plagiarism_detection"

DOCUMENTS_COLLECTION = "documents"
COMPARISON_RESULTS_COLLECTION = "comparison_results"

async_client: Optional[AsyncIOMotorClient] = None
sync_client: Optional[MongoClient] = None

async def get_database():
    return async_client[DB_NAME]

def get_sync_database():
    return sync_client[DB_NAME]


async def connect_to_mongodb():
    global async_client, sync_client
    async_client = AsyncIOMotorClient(MONGODB_URL)
    sync_client = MongoClient(MONGODB_URL)

    try:
        sync_client.admin.command('ismaster')
        print("Connected to MongoDB")   
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        raise e

async def close_mongodb_connection():
    global async_client, sync_client
    if async_client:
        async_client.close()
    if sync_client:
        sync_client.close()
    print("Connection to MongoDB closed")

async def get_documents_collection():
    db = await get_database()
    return db[DOCUMENTS_COLLECTION]

async def get_comparison_results_collection():
    db = await get_database()
    return db[COMPARISON_RESULTS_COLLECTION]
