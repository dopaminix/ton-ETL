import requests
import logging
import json
from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["ton_data"]
txn_collection = db["transactions"]
account_collection = db["accounts"]

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def fetch_account_info(api_url, address):
    """
    Fetch account information for a given address from the TON API.
    :param api_url: The API endpoint URL.
    :param address: The address to query.
    :return: Response JSON or None if request fails.
    """
    params = {
        "address": address,
        "use_v2": "true"
    }
    
    try:
        logging.info(f"Fetching account info for {address}...")
        response = requests.get(api_url, params=params)

        if response.status_code == 200:
            logging.info(f"Account info fetched successfully for {address}.")
            return response.json()
        else:
            logging.error(f"Failed to fetch account info for {address}: {response.status_code}, {response.text}")
            return None

    except requests.RequestException as e:
        logging.error(f"Request error for {address}: {e}")
        return None


# Main process
if __name__ == "__main__":
    API_URL = "https://toncenter.com/api/v3/addressInformation"

    # Fetch all transactions from MongoDB
    transactions = txn_collection.find({}, {"account": 1, "_id": 0})

    for txn in transactions:
        address = txn.get("account")
        if not address:
            logging.warning("Skipping transaction with no account field.")
            continue

        # Fetch account information
        account_data = fetch_account_info(API_URL, address)

        if account_data:

            account_record = {
                "address": address,
                "balance": account_data.get("balance"),
                "last_transaction_lt": account_data.get("last_transaction_lt"),
                "last_transaction_hash": account_data.get("last_transaction_hash"),
                "frozen_hash": account_data.get("frozen_hash"),
                "status": account_data.get("status")
                # "code": account_data("code")  error :    "code": account_data("code")
                                                                # TypeError: 'dict' object is not callable
            }

            # Save response in MongoDB account collection
            account_collection.update_one(
                {"address": address},  # Find by address
                {"$set": account_data},  # Update with new data
                upsert=True  # Insert if not exists
            )
            logging.info(f"Account info saved for {address}.")

    logging.info("Account information fetching completed.")
