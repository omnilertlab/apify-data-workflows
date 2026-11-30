"""Starter: OpenFDA Recalls & Enforcement (omnilertlab/openfda-enforcement-recalls).

Runs the paid Apify Actor with its default input and prints the results.
Requires: pip install apify-client
Set APIFY_TOKEN to your Apify token (never hard-code it).
Store page: https://apify.com/omnilertlab/openfda-enforcement-recalls
Pricing: $0.00005 per run start + $0.002 per result item.
"""

import os

from apify_client import ApifyClient

RUN_INPUT = {
    "category": "drug",
    "classification": "",
    "deduplicate": False,
    "endDate": "",
    "maxResults": 5,
    "search": "",
    "startDate": "",
    "status": ""
}

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("omnilertlab/openfda-enforcement-recalls").call(run_input=RUN_INPUT)
print("Run:", run["id"], run["status"])
items = client.dataset(run["defaultDatasetId"]).list_items().items
print(f"Got {len(items)} items:")
for item in items:
    print(item)
