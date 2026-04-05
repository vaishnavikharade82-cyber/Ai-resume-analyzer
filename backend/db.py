from pymongo import MongoClient

# connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")

# database
db = client["resume_analyzer"]

# collection
collection = db["history"]