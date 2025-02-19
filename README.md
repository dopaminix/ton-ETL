# Ton ETL Project

## Overview
This project extracts and stores TON blockchain data (blocks & transactions) into MongoDB.

## Installation
1. Clone the repo: https://github.com/mAasim1026/ton-ETL.git

2. Install dependencies: pip install -r requirements.txt

3. Set up MongoDB.

## MongoDB Schema

This project uses **MongoDB** to store fetched TON blockchain data. Below is the database schema:

### **Database Name:** `ton_data`
### **Collections:**

| Collection Name           | Description |
|--------------------------|-------------|
| `accounts`               | Stores account details fetched from transactions. |
| `adjacent_txns`          | Stores transactions adjacent to fetched transactions. |
| `adjacent_txns_trace_id` | Indexes adjacent transactions by trace ID. |
| `blocks`                 | Stores block data (workchain, shard, seqno, etc.). |
| `transactions`           | Contains detailed transaction data per block. |

All scripts interact with these collections to fetch, store, and process blockchain data efficiently.


## Usage
Run the pipeline with a block count limit:
./run_pipeline_param_limit.sh < limit >


Run the pipeline to fetch a specific block:
./run_pipeline_workchain_shard_seqno.sh < workchain > < shard > < seqno >

