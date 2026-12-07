import os

from pymongo import MongoClient


def get_database():
    uri = os.getenv(
        "MONGODB_URI",
        "mongodb://admin:password@127.0.0.1:27017/?authSource=admin",
    )
    client = MongoClient(uri)
    return client, client[os.getenv("MONGO_DATABASE", "aqualife_docs")]
