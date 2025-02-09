#!/bin/bash

if [ $# -eq 0 ]; then
    echo "Usage: $0 <number_of_blocks>"
    exit 1
fi

# Get the block count from the first argument
NUMBER_OF_BLOCKS=$1

echo "Fetching $NUMBER_OF_BLOCKS block(s)..."

# Run block script with input redirection
if echo "$NUMBER_OF_BLOCKS" | python3 fetch_ton_block_data.py; then
    echo "Blocks fetched successfully. Now fetching transactions..."
    
    # Run transaction-related scripts
    python3 fetch_ton_txn_data.py
    # python3 fetch_ton_address_info_data.py
    # python3 fetch_ton_adjacent_txns_data_from_last_transaction_hash.py
    python3 fetch_ton_adjacent_txns_data_from_transactions_trace_id.py
else
    echo "Error fetching blocks. Aborting transaction fetch."
    exit 1
fi
