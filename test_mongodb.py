import os
import certifi
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
client = MongoClient(
    os.environ["MONGODB_URI"],
    tls=True,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=30000,
)

client.admin.command("ping")
print("Connected successfully")
client.close()