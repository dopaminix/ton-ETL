#!/bin/bash

if [ $# -ne 3 ]; then
    echo "Usage: $0 <workchain> <shard> <seqno>"
    exit 1
fi

# Get the block count from the first argument
WORKCHAIN=$1
SHARD=$2
SEQNO=$3

echo "Fetching block data for workchain=$WORKCHAIN, shard=$SHARD, seqno=$SEQNO..."

# Run block script with input redirection
echo "<workchain shard seqno>"
if echo -e "$WORKCHAIN $SHARD $SEQNO" | python3 fetch_ton_block_data.py; then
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
