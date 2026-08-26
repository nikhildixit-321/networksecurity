import os
import sys
import json
from pathlib import Path

import certifi
import pandas as pd
import pymongo
from dotenv import load_dotenv

from networksecurity.exception.exception import NetworkSecurityException


load_dotenv()

MONGO_DB_URL = os.getenv("MONGODB_URI")


class NetworkDataExtract:

    def __init__(self):
        if not MONGO_DB_URL:
            raise ValueError(
                "MONGODB_URI is missing. Add it to the .env file."
            )

    def csv_to_json_converter(self, file_path):
        try:
            data = pd.read_csv(file_path)

            data.reset_index(drop=True, inplace=True)

            records = list(
                json.loads(data.T.to_json()).values()
            )

            return records

        except Exception as e:
            raise NetworkSecurityException(e, sys) from e

    def insert_data_mongodb(self, records, database, collection):
        try:
            with pymongo.MongoClient(
                MONGO_DB_URL,
                tls=True,
                tlsCAFile=certifi.where(),
                serverSelectionTimeoutMS=30000,
            ) as mongo_client:

                mongo_client.admin.command("ping")

                db = mongo_client[database]

                result = db[collection].insert_many(records)

                return len(result.inserted_ids)

        except Exception as e:
            raise NetworkSecurityException(e, sys) from e


if __name__ == "__main__":

    FILE_PATH = Path("Network_data") / "phishingData.csv"
    DATABASE = "NIKHIL"
    COLLECTION = "NetworkData"

    network_obj = NetworkDataExtract()

    records = network_obj.csv_to_json_converter(
        file_path=FILE_PATH
    )
    
    no_of_records = network_obj.insert_data_mongodb(
        records,
        DATABASE,
        COLLECTION
    )

    print(f"Successfully inserted {no_of_records} records.")