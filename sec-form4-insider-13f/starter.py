"""Starter: SEC Form 4 Insider Trades & 13F Holdings (omnilertlab/sec-form4-insider-13f).

Runs the paid Apify Actor with its default input and prints the results.
Requires: pip install apify-client
Set APIFY_TOKEN to your Apify token (never hard-code it).
Store page: https://apify.com/omnilertlab/sec-form4-insider-13f
Pricing: $0.00005 per run start + $0.002 per result item.
"""

import os

from apify_client import ApifyClient

RUN_INPUT = {
    "endDate": "",
    "include13F": true,
    "includeForm4": true,
    "deduplicate": False,
    "maxResults": 5,
    "startDate": "",
    "tickers": [
        "AAPL"
    ]
}

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("omnilertlab/sec-form4-insider-13f").call(run_input=RUN_INPUT)
print("Run:", run["id"], run["status"])
items = client.dataset(run["defaultDatasetId"]).list_items().items
print(f"Got {len(items)} items:")
for item in items:
    print(item)
