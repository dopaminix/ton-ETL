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
        "prev_trans_lt": transaction.get("prev_trans_lt"),
        "orig_status": transaction.get("orig_status"),
        "end_status": transaction.get("end_status"),
        "total_fees": transaction.get("total_fees"),
        #description
        "type": transaction.get("description", {}).get("type"),  
        "aborted": transaction.get("description", {}).get("aborted"),
        "destroyed": transaction.get("description", {}).get("destroyed"), 
        "is_tock": transaction.get("description", {}).get("is_tock"), 

       # description -> storage_phase
        "storage_fees_collected": transaction.get("description", {}).get("storage_ph", {}).get("storage_fees_collected"),
        "status_change": transaction.get("description", {}).get("storage_ph", {}).get("status_change"),

        # description -> compute_phase
        "skipped": transaction.get("description", {}).get("compute_ph", {}).get("skipped"),
        "success": transaction.get("description", {}).get("compute_ph", {}).get("success"),
        "msg_state_used": transaction.get("description", {}).get("compute_ph", {}).get("msg_state_used"),
        "account_activated": transaction.get("description", {}).get("compute_ph", {}).get("account_activated"),
        "gas_fees": transaction.get("description", {}).get("compute_ph", {}).get("gas_fees"),
        "gas_used": transaction.get("description", {}).get("compute_ph", {}).get("gas_used"),
        "gas_limit": transaction.get("description", {}).get("compute_ph", {}).get("gas_limit"),
        "mode": transaction.get("description", {}).get("compute_ph", {}).get("mode"),
        "exit_code": transaction.get("description", {}).get("compute_ph", {}).get("exit_code"),
        "vm_steps": transaction.get("description", {}).get("compute_ph", {}).get("vm_steps"),
        "vm_init_state_hash": transaction.get("description", {}).get("compute_ph", {}).get("vm_init_state_hash"),
        "vm_final_state_hash": transaction.get("description", {}).get("compute_ph", {}).get("vm_final_state_hash"),

        # description -> action
        "action_success": transaction.get("description", {}).get("action", {}).get("success"),
        "action_valid": transaction.get("description", {}).get("action", {}).get("valid"),
        "action_no_funds": transaction.get("description", {}).get("action", {}).get("no_funds"),
        "action_status_change": transaction.get("description", {}).get("action", {}).get("status_change"),
        "action_result_code": transaction.get("description", {}).get("action", {}).get("result_code"),
        "tot_actions": transaction.get("description", {}).get("action", {}).get("tot_actions"),
        "spec_actions": transaction.get("description", {}).get("action", {}).get("spec_actions"),
        "skipped_actions": transaction.get("description", {}).get("action", {}).get("skipped_actions"),
        "msgs_created": transaction.get("description", {}).get("action", {}).get("msgs_created"),
        "action_list_hash": transaction.get("description", {}).get("action", {}).get("action_list_hash"),
        "tot_msg_cells": transaction.get("description", {}).get("action", {}).get("tot_msg_size", {}).get("cells"),
        "tot_msg_bits": transaction.get("description", {}).get("action", {}).get("tot_msg_size", {}).get("bits"),

        # block_ref
        "workchain": transaction.get("block_ref", {}).get("workchain"),
        "shard": transaction.get("block_ref", {}).get("shard"),
        "seqno": transaction.get("block_ref", {}).get("seqno"),

         # account_state_before
        "account_state_before_hash": transaction.get("account_state_before", {}).get("hash"),
        "account_state_before_balance": transaction.get("account_state_before", {}).get("balance"),
        "account_state_before_status": transaction.get("account_state_before", {}).get("account_status"),
        "account_state_before_frozen_hash": transaction.get("account_state_before", {}).get("frozen_hash"),
        "account_state_before_data_hash": transaction.get("account_state_before", {}).get("data_hash"),
        "account_state_before_code_hash": transaction.get("account_state_before", {}).get("code_hash"),

        # account_state_after
        "account_state_after_hash": transaction.get("account_state_after", {}).get("hash"),
        "account_state_after_balance": transaction.get("account_state_after", {}).get("balance"),
        "account_state_after_status": transaction.get("account_state_after", {}).get("account_status"),
        "account_state_after_frozen_hash": transaction.get("account_state_after", {}).get("frozen_hash"),
        "account_state_after_data_hash": transaction.get("account_state_after", {}).get("data_hash"),
        "account_state_after_code_hash": transaction.get("account_state_after", {}).get("code_hash"),

        # in_msg and out_msgs
        "in_msg": {
        "hash": transaction.get("in_msg", {}).get("hash"),
        "source": transaction.get("in_msg", {}).get("source"),
        "destination": transaction.get("in_msg", {}).get("destination"),
        "value": transaction.get("in_msg", {}).get("value"),
        "fwd_fee": transaction.get("in_msg", {}).get("fwd_fee"),
        "ihr_fee": transaction.get("in_msg", {}).get("ihr_fee"),
        "created_lt": transaction.get("in_msg", {}).get("created_lt"),
        "created_at": transaction.get("in_msg", {}).get("created_at"),
        "opcode": transaction.get("in_msg", {}).get("opcode"),
        "ihr_disabled": transaction.get("in_msg", {}).get("ihr_disabled"),
        "bounce": transaction.get("in_msg", {}).get("bounce"),
        "bounced": transaction.get("in_msg", {}).get("bounced"),
        "import_fee": transaction.get("in_msg", {}).get("import_fee"),

        # message_content
        "message_content_hash": transaction.get("in_msg", {}).get("message_content", {}).get("hash"),
        "message_content_body": transaction.get("in_msg", {}).get("message_content", {}).get("body"),
        "message_content_decoded": transaction.get("in_msg", {}).get("message_content", {}).get("decoded"),

        # init_state
        "init_state": transaction.get("in_msg", {}).get("init_state")
        } if transaction.get("in_msg") else None,
        "out_msgs": [
        {
            "hash": msg.get("hash"),
            "source": msg.get("source"),
            "destination": msg.get("destination"),
            "value": msg.get("value"),
            "fwd_fee": msg.get("fwd_fee"),
            "ihr_fee": msg.get("ihr_fee"),
            "created_lt": msg.get("created_lt"),
            "created_at": msg.get("created_at"),
            "opcode": msg.get("opcode"),
            "ihr_disabled": msg.get("ihr_disabled"),
            "bounce": msg.get("bounce"),
            "bounced": msg.get("bounced"),
            "import_fee": msg.get("import_fee"),

            # message_content
            "message_content_hash": msg.get("message_content", {}).get("hash"),
            "message_content_body": msg.get("message_content", {}).get("body"),
            "message_content_decoded": msg.get("message_content", {}).get("decoded"),

            # init_state
            "init_state": msg.get("init_state")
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
