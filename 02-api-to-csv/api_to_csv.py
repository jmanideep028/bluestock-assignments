"""
Call a public REST API (CoinGecko), inspect the JSON, and save it as CSV.

Run:  pip install requests pandas
      python api_to_csv.py
"""
import json
import requests
import pandas as pd

URL = "https://api.coingecko.com/api/v3/coins/markets"

# Query parameters: the part after "?" in the URL, passed as a dict
params = {
    "vs_currency": "inr",      # prices in Indian rupees
    "order": "market_cap_desc",
    "per_page": 20,            # number of coins to return
    "page": 1,
}

# Authentication: this endpoint works without a key. If you get a demo key,
# uncomment the header below (keys go in headers, never in code you share).
headers = {
    # "x-cg-demo-api-key": "YOUR_KEY_HERE",
}

# 1. HTTP GET request
response = requests.get(URL, params=params, headers=headers, timeout=30)
print("Status code:", response.status_code)   # 200 = OK, 429 = rate limited
response.raise_for_status()

# 2. Inspect the JSON
data = response.json()                         # list of dicts
print("Type:", type(data).__name__, "| records:", len(data))
print("Fields:", list(data[0].keys()))
print(json.dumps(data[0], indent=2)[:800])     # peek at the first record

# 3. Convert to a table. json_normalize flattens nested objects (e.g. roi.times -> roi_times)
df = pd.json_normalize(data, sep="_")

# 4. Keep useful columns and save
cols = [
    "market_cap_rank", "name", "symbol", "current_price", "market_cap",
    "total_volume", "high_24h", "low_24h", "price_change_percentage_24h",
]
df = df[cols]
df.to_csv("crypto_markets.csv", index=False)
print("Saved crypto_markets.csv", df.shape)

# 5. Quick analysis
print(df.describe())
print("\nTop 3 gainers (24h):")
print(df.nlargest(3, "price_change_percentage_24h")[["name", "price_change_percentage_24h"]])