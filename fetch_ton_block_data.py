import requests
import logging
import json
import pymongo #pip install pymongo requests


# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def fetch_and_save_ton_data(api_url, params, output_file):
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
            with open(output_file, 'w') as file:
                json.dump(response_json_format, file, indent=4)
            logging.info(f"Response saved successfully in '{output_file}'.")
        else:
            logging.error(f"API request failed with status code {response.status_code}: {response.text}")

    except requests.RequestException as e:
        logging.error(f"An error occurred while fetching data: {e}")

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

    fetch_and_save_ton_data(API_URL, PARAMETERS, OUTPUT_FILE)
