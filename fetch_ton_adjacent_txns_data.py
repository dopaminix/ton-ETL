import requests
import logging
from pymongo import MongoClient
import json
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["ton_data"]  # Database name
collection = db["adjacent_txns"]  # Collection name

# API URL
API_URL = "https://toncenter.com/api/v3/adjacentTransactions"

# Function to filter transaction data
def filter_transaction_data(transaction):
    return {
        "account": transaction.get("account"),
        "hash": transaction.get("hash"),
        "lt": transaction.get("lt"),
        "now": transaction.get("now"),
        "mc_block_seqno": transaction.get("mc_block_seqno"),
        "trace_id": transaction.get("trace_id"),
        "prev_trans_hash": transaction.get("prev_trans_hash"),
        "block_ref": transaction.get("block_ref"),
        "description_type": transaction.get("description", {}).get("type"),  # Only "type" from "description"
        "in_msg": {
            "source": transaction.get("in_msg", {}).get("source"),
            "destination": transaction.get("in_msg", {}).get("destination"),
            "value": transaction.get("in_msg", {}).get("value"),
        } if transaction.get("in_msg") else None,
        "out_msgs": [
            {
                "source": msg.get("source"),
                "destination": msg.get("destination"),
                "value": msg.get("value"),
            }
            for msg in transaction.get("out_msgs", [])
        ],
    }

# Function to fetch adjacent transactions
def fetch_adjacent_transactions(api_url, hash_value, direction):
    params = {
        "hash": hash_value,
        "direction": direction
    }
    try:
        response = requests.get(api_url, params=params)
        if response.status_code == 200:
            data = response.json()
            return data.get("transactions", [])
        else:
            logging.error(f"Failed to fetch transactions: {response.status_code} - {response.text}")
            return []
    except requests.RequestException as e:
        logging.error(f"Error fetching transactions: {e}")
        return []

# Main function to fetch and save transactions iteratively
def process_transactions(starting_hash, direction="out"): #out/in
    hash_to_process = starting_hash
    seen_hashes = set()  # To avoid duplicate processing

    while hash_to_process:
        logging.info(f"Fetching adjacent transactions for hash: {hash_to_process}")
        transactions = fetch_adjacent_transactions(API_URL, hash_to_process, direction)

        if not transactions:
            logging.info("No more transactions found. Stopping.")
            break

        for transaction in transactions:
            filtered_data = filter_transaction_data(transaction)

            # Check if transaction is already in the database
            if collection.find_one({"hash": filtered_data["hash"]}):
                logging.info(f"Transaction with hash {filtered_data['hash']} already exists. Skipping.")
                continue

            # Save filtered transaction data to MongoDB
            collection.insert_one(filtered_data)
            logging.info(f"Saved transaction: {filtered_data['hash']}")

            # Add the hash to the seen list and prepare the next hash
            seen_hashes.add(filtered_data["hash"])
            hash_to_process = filtered_data["hash"]

        time.sleep(1)  # Avoid hitting the API rate limit

# Entry point
if __name__ == "__main__":
    # Get the starting hash from the user
    starting_hash = input("Enter the starting transaction hash: ").strip()
    if not starting_hash:
        logging.error("No starting hash provided. Exiting.")
        exit(1)

    # Fetch and process transactions
    process_transactions(starting_hash)
