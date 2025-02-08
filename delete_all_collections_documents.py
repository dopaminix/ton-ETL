from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["ton_data"]  # Database name

# Collections to clear
collections_to_clear = ["accounts", "adjacent_txns_last_txn_history", "adjacent_txns_trace_id","blocks", "transactions"]

# Delete all documents from each collection
for collection_name in collections_to_clear:
    collection = db[collection_name]
    delete_result = collection.delete_many({})
    print(f"Deleted {delete_result.deleted_count} documents from {collection_name}")

print("All specified collections have been cleared.")
