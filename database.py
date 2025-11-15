from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")

try:
    client = MongoClient(MONGODB_URI)
    # Test the database connection
    client.admin.command('ping')
    print("Successfully connected to MongoDB!")
except ConnectionFailure as e: # If connection fails
    print(f"Could not connect to MongoDB: {e}")
    raise

db = client["kitchen_inventory"]
raw_materials_collection = db["raw_materials"]

def get_database(): # Get the database current postion
    return db

def get_raw_materials_collection(): # Get the database data for the raw material
    return raw_materials_collection
