import requests
import logging
from pymongo import MongoClient
import json
import time
from collections import deque

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["ton_data"] 
transactions_collection = db["transactions"]  # Source collection for last_transaction_hash
adjacent_txns_collection = db["adjacent_txns_trace_id"]  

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
        "prev_trans_lt": transaction.get("prev_trans_lt"),
        "orig_status": transaction.get("orig_status"),
        "end_status": transaction.get("end_status"),
        "total_fees": transaction.get("total_fees"),
        #description
        "description.type": transaction.get("description", {}).get("type"),  
        "description.aborted": transaction.get("description", {}).get("aborted"),
        "description.destroyed": transaction.get("description", {}).get("destroyed"), 
        "description.is_tock": transaction.get("description", {}).get("is_tock"), 

       # description -> storage_phase
        "description.storage_ph.storage_fees_collected": transaction.get("description", {}).get("storage_ph", {}).get("storage_fees_collected"),
        "description.storage_ph.status_change": transaction.get("description", {}).get("storage_ph", {}).get("status_change"),

        # description -> compute_phase
        "description.compute_ph.skipped": transaction.get("description", {}).get("compute_ph", {}).get("skipped"),
        "description.compute_ph.success": transaction.get("description", {}).get("compute_ph", {}).get("success"),
        "description.compute_ph.msg_state_used": transaction.get("description", {}).get("compute_ph", {}).get("msg_state_used"),
        "description.compute_ph.account_activated": transaction.get("description", {}).get("compute_ph", {}).get("account_activated"),
        "description.compute_ph.gas_fees": transaction.get("description", {}).get("compute_ph", {}).get("gas_fees"),
        "description.compute_ph.gas_used": transaction.get("description", {}).get("compute_ph", {}).get("gas_used"),
        "description.compute_ph.gas_limit": transaction.get("description", {}).get("compute_ph", {}).get("gas_limit"),
        "description.compute_ph.mode": transaction.get("description", {}).get("compute_ph", {}).get("mode"),
        "description.compute_ph.exit_code": transaction.get("description", {}).get("compute_ph", {}).get("exit_code"),
        "description.compute_ph.vm_steps": transaction.get("description", {}).get("compute_ph", {}).get("vm_steps"),
        "description.compute_ph.vm_init_state_hash": transaction.get("description", {}).get("compute_ph", {}).get("vm_init_state_hash"),
        "description.compute_ph.vm_final_state_hash": transaction.get("description", {}).get("compute_ph", {}).get("vm_final_state_hash"),

        # description -> action
        "description.action.success": transaction.get("description", {}).get("action", {}).get("success"),
        "description.action.valid": transaction.get("description", {}).get("action", {}).get("valid"),
        "description.action.no_funds": transaction.get("description", {}).get("action", {}).get("no_funds"),
        "description.action.status_change": transaction.get("description", {}).get("action", {}).get("status_change"),
        "description.action.total_fwd_fees": transaction.get("description", {}).get("action", {}).get("total_fwd_fees"),
        "description.action.total_action_fees": transaction.get("description", {}).get("action", {}).get("total_action_fees"),

        "description.action.result_code": transaction.get("description", {}).get("action", {}).get("result_code"),
        "description.action.tot_actions": transaction.get("description", {}).get("action", {}).get("tot_actions"),
        "description.action.spec_actions": transaction.get("description", {}).get("action", {}).get("spec_actions"),
        "description.action.skipped_actions": transaction.get("description", {}).get("action", {}).get("skipped_actions"),
        "description.action.msgs_created": transaction.get("description", {}).get("action", {}).get("msgs_created"),
        "description.action.action_list_hash": transaction.get("description", {}).get("action", {}).get("action_list_hash"),
        "description.action.tot_msg_size.cells": transaction.get("description", {}).get("action", {}).get("tot_msg_size", {}).get("cells"),
        "description.action.tot_msg_size.bits": transaction.get("description", {}).get("action", {}).get("tot_msg_size", {}).get("bits"),

        # block_ref
        "block_ref.workchain": transaction.get("block_ref", {}).get("workchain"),
        "block_ref.shard": transaction.get("block_ref", {}).get("shard"),
        "block_ref.seqno": transaction.get("block_ref", {}).get("seqno"),

         # account_state_before
        "account_state_before.hash": transaction.get("account_state_before", {}).get("hash"),
        "account_state_before.balance": transaction.get("account_state_before", {}).get("balance"),
        "account_state_before.status": transaction.get("account_state_before", {}).get("account_status"),
        "account_state_before.frozen_hash": transaction.get("account_state_before", {}).get("frozen_hash"),
        "account_state_before.data_hash": transaction.get("account_state_before", {}).get("data_hash"),
        "account_state_before.code_hash": transaction.get("account_state_before", {}).get("code_hash"),

        # account_state_after
        "account_state_after.hash": transaction.get("account_state_after", {}).get("hash"),
        "account_state_after.balance": transaction.get("account_state_after", {}).get("balance"),
        "account_state_after.status": transaction.get("account_state_after", {}).get("account_status"),
        "account_state_after.frozen_hash": transaction.get("account_state_after", {}).get("frozen_hash"),
        "account_state_after.data_hash": transaction.get("account_state_after", {}).get("data_hash"),
        "account_state_after.code_hash": transaction.get("account_state_after", {}).get("code_hash"),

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

# Function to fetch adjacent transactions with retry logic
def fetch_adjacent_transactions(api_url, hash_value, direction, max_retries=3):
    params = {
        "hash": hash_value,
        "direction": direction
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.get(api_url, params=params)
            
            # Force a 500 error for testing
            # response = type('Response', (object,), {"status_code": 500, "text": "Simulated Server Error"})()


            if response.status_code == 200:
                data = response.json()
                return data.get("transactions", [])

            elif 500 <= response.status_code < 600:  # Handle 500-series errors
                logging.warning(f"Server error {response.status_code} encountered. Retrying in 5 seconds... (Attempt {attempt + 1}/{max_retries})")
                time.sleep(5)  # Wait before retrying
                continue  # Retry the request

            else:
                logging.error(f"Failed to fetch transactions: {response.status_code} - {response.text}")
                return []  # Stop retrying for non-500 errors

        except requests.RequestException as e:
            logging.error(f"Error fetching transactions: {e}")
            return []

    logging.error(f"Max retries reached for hash {hash_value}. Skipping.")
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
            if adjacent_txns_collection.find_one({"hash": filtered_data["hash"]}):
                logging.info(f"Transaction with hash {filtered_data['hash']} already exists. Skipping.")
                continue

            # Save filtered transaction data to MongoDB
            adjacent_txns_collection.insert_one(filtered_data)
            logging.info(f"Saved transaction: {filtered_data['hash']}")

            # Add the hash to the seen list and prepare the next hash
            seen_hashes.add(filtered_data["hash"])
            hash_to_process = filtered_data["hash"]

        time.sleep(1)  # Avoid hitting the API rate limit

# Main execution
if __name__ == "__main__":
    logging.info("Fetching last transaction hashes from transactions collection...")

    # Fetch distinct trace_id values instead of iterating over all documents
    transactions_trace_ids = transactions_collection.distinct("trace_id")  
    # print(transactions_trace_ids)
    for transaction_hash in transactions_trace_ids:
        if not transaction_hash:
            logging.warning(f"Skipping entry with missing trace_id.")
            continue

        logging.info(f"Processing transactions for trace_id: {transaction_hash}")
        process_transactions(transaction_hash)
        print(f"----------------------------------------DONE PROCESSING TXN WITH TRACE_ID AS HASH: {transaction_hash}----------------------------------------------------------------------------")

    logging.info("Finished processing all transactions.")
