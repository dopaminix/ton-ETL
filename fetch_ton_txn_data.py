import requests
import logging
import json
from pymongo import MongoClient #pip install pymongo requests

#connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["ton_data"] #db name
collection =db["transactions"] #collection name

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


#filter transactions 
def filter_transaction_data(transaction):
    filtered = {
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
        ]
    }
    return filtered


def fetch_and_save_ton_txn_data(api_url, params, output_file):
    """
    Fetches data from the TON API and saves the response to a file.

    :param api_url: The API endpoint URL.
    :param params: Dictionary of query parameters.
    :param output_file: File path to save the response.
    """
    try:
        logging.info("Sending request to the API...")
        response = requests.get(api_url, params=params)

        # Check if the request was successful
        if response.status_code == 200:
            logging.info("API request successful. Saving response to file...")
            response_json_format = response.json()
            response_data = response.json()
            transactions = response_data.get("transactions", [])

            with open(output_file, 'w') as file:
                json.dump(response_json_format, file, indent=4)
            logging.info(f"Response saved successfully in '{output_file}'.")
        else:
            logging.error(f"API request failed with status code {response.status_code}: {response.text}")

    except requests.RequestException as e:
        logging.error(f"An error occurred while fetching data: {e}")
    
    # Process and save each transaction
    for transaction in transactions:
        filtered_data = filter_transaction_data(transaction)
        collection.insert_one(filtered_data)
        
    logging.info(f"Filtered transactions saved to MongoDB successfully...")

# Main configuration
if __name__ == "__main__":
    API_URL = "https://toncenter.com/api/v3/transactions"

    # Get user input for the limit parameter
    try:
        limit = int(input("Enter the limit for the number of blocks to fetch: "))
        if limit <= 0:
            raise ValueError("Limit must be a positive integer.")
    except ValueError as e:
        logging.error(f"Invalid input: {e}")
        exit(1)

    PARAMETERS = {
        "limit": limit,    # User-defined limit
        "offset": 0,       # Starting offset
        "sort": "desc"     # Sort order
    }
    OUTPUT_FILE = "response_txn_data.txt"

    fetch_and_save_ton_txn_data(API_URL, PARAMETERS, OUTPUT_FILE)
