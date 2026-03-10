from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "recipes_db")

client = MongoClient(MONGODB_URL)
db = client[MONGODB_DB_NAME]

# для удобства
recipes_collection = db["recipes"]