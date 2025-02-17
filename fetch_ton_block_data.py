import requests
import logging
import json
from pymongo import MongoClient #pip install pymongo requests
import sys

#connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["ton_data"] #db name
collection =db["blocks"] #collection name



# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

#filtere data
def filter_block_data(block):
    prev_blocks = block.get("prev_blocks", [])
    first_prev_block = prev_blocks[0] if prev_blocks else {}

    return {
         "workchain": block.get("workchain"),
        "shard": block.get("shard"),
        "seqno": block.get("seqno"),
        "root_hash": block.get("root_hash"),
        "file_hash": block.get("file_hash"),
        "global_id": block.get("global_id"),
        "version": block.get("version"),
        "after_merge": block.get("after_merge"),
        "before_split": block.get("before_split"),
        "after_split": block.get("after_split"),
        "want_merge": block.get("want_merge"),
        "want_split": block.get("want_split"),
        "key_block": block.get("key_block"),
        "vert_seqno_incr": block.get("vert_seqno_incr"),
        "flags": block.get("flags"),
        "gen_utime": block.get("gen_utime"),
        "start_lt": block.get("start_lt"),
        "end_lt": block.get("end_lt"),
        "validator_list_hash_short": block.get("validator_list_hash_short"),
        "gen_catchain_seqno": block.get("gen_catchain_seqno"),
        "min_ref_mc_seqno": block.get("min_ref_mc_seqno"),
        "prev_key_block_seqno": block.get("prev_key_block_seqno"),
        "vert_seqno": block.get("vert_seqno"),
        "master_ref_seqno": block.get("master_ref_seqno"),
        "rand_seed": block.get("rand_seed"),
        "created_by": block.get("created_by"),
        "tx_count": block.get("tx_count"),
        "masterchain_block_ref.workchain": block.get("masterchain_block_ref",{}).get("workchain"),
        "masterchain_block_ref.shard": block.get("masterchain_block_ref",{}).get("shard"),
        "masterchain_block_ref.seqno": block.get("masterchain_block_ref",{}).get("seqno"),
        "prev_blocks.workchain": first_prev_block.get("workchain"),
        "prev_blocks.shard": first_prev_block.get("shard"),
        "prev_blocks.seqno": first_prev_block.get("seqno"),
    }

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
            # response_json_format = response.json()
            response_data = response.json()
            blocks = response_data.get("blocks", [])

            # with open(output_file, 'w') as file:
            #     json.dump(response_json_format, file, indent=4)
            # logging.info(f"Response saved successfully in '{output_file}'.")

             # Process and save each block
            for block in blocks:
                filtered_data = filter_block_data(block)
                collection.insert_one(filtered_data)

            logging.info("Filtered block data saved to MongoDB successfully.")

        else:
            logging.error(f"API request failed with status code {response.status_code}: {response.text}")

    except requests.RequestException as e:
        logging.error(f"An error occurred while fetching data: {e}")

# Main configuration
if __name__ == "__main__":
    API_URL = "https://toncenter.com/api/v3/blocks"

    # Get user input for the limit parameter
    try:
        limit = int(input())
        
        #for block with workchain, seqno, shard
        # inputs = sys.stdin.read().strip().split()
        # if len(inputs) != 3:
        #     raise ValueError("Expected 3 inputs: workchain, shard, seqno.")

        # workchain = int(inputs[0])
        # shard = inputs[1]  # Keep shard as a string
        # seqno = int(inputs[2])
        # if workchain < 0 or seqno <= 0:
        #     raise ValueError("Value must be a positive integer.")
    except ValueError as e:
        logging.error(f"Invalid input: {e}")
        exit(1)

    PARAMETERS = {
        # "workchain" : workchain,
        # "shard": shard,
        # "seqno": seqno,
        "limit": limit,    # User-defined limit
        "offset": 0,       # Starting offset
        "sort": "desc"     # Sort order
    }
    OUTPUT_FILE = "response_block_data.txt"

    fetch_and_save_ton_blocks_data(API_URL, PARAMETERS, OUTPUT_FILE)
    
    print("----------------------------------------BLOCK FETCH ENDED----------------------------------------------------------------------------")
