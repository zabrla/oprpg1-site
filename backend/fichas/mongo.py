import os
from pymongo import MongoClient

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI)
db = client["oprpg_db"]

personagens_collection = db["personagens"]
usuarios_collection = db["usuarios"]
usuarios_collection.create_index("username", unique=True)