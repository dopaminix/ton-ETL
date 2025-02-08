import requests

def get_usdt_to_ton_rate():
    url = "https://api.coingecko.com/api/v3/simple/price?ids=the-open-network,tether&vs_currencies=usd"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        ton_price = data.get("the-open-network", {}).get("usd")
        usdt_price = data.get("tether", {}).get("usd")
        
        if ton_price and usdt_price:
            usdt_to_ton = usdt_price / ton_price
            return usdt_to_ton
        else:
            return "Error: Could not retrieve price data."
    else:
        return f"Error: API request failed with status code {response.status_code}"

if __name__ == "__main__":
    rate = get_usdt_to_ton_rate()
    print(f"1 USDT ≈ {rate:.6f} TON" if isinstance(rate, float) else rate)
