import requests
import logging
import json
from pymongo import MongoClient #pip install pymongo requests


#connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["ton_data"] #db name
collection =db["blocks"] #collection name



# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# fetch data from the API

def fetch_and_save_ton_blocks_data(api_url, params, output_file):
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
            blocks = response_data.get("blocks", [])

            with open(output_file, 'w') as file:
                json.dump(response_json_format, file, indent=4)
            logging.info(f"Response saved successfully in '{output_file}'.")
        else:
            blocks = []
            logging.error(f"API request failed with status code {response.status_code}: {response.text}")

    except requests.RequestException as e:
        logging.error(f"An error occurred while fetching data: {e}")

    # Extract Required fields and save to MongoDB
    required_fields = [
    "workchain", 
    "shard", 
    "seqno", 
    "root_hash", 
    "file_hash", 
    "global_id", 
    "version", 
    "after_merge", 
    "before_split", 
    "after_split", 
    "want_merge", 
    "want_split", 
    "key_block", 
    "vert_seqno_incr", 
    "flags", 
    "gen_utime", 
    "start_lt", 
    "end_lt", 
    "validator_list_hash_short", 
    "gen_catchain_seqno", 
    "min_ref_mc_seqno", 
    "prev_key_block_seqno", 
    "vert_seqno", 
    "master_ref_seqno", 
    "rand_seed", 
    "created_by", 
    "tx_count", 
    "masterchain_block_ref", 
    "prev_blocks"
]


    for block in blocks:
         # Extract only the required fields
        filtered_block = {field: block.get(field) for field in required_fields}
        
        # Insert the filtered block into MongoDB
        collection.insert_one(filtered_block)
    logging.info("Data saved to MongoDB successfully....")

# Main configuration
if __name__ == "__main__":
    API_URL = "https://toncenter.com/api/v3/blocks"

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
    OUTPUT_FILE = "response_block_data.txt"

    fetch_and_save_ton_blocks_data(API_URL, PARAMETERS, OUTPUT_FILE)
