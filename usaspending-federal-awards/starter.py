"""Starter: US Federal Spending & Contract Awards (omnilertlab/usaspending-federal-awards).

Runs the paid Apify Actor with its default input and prints the results.
Requires: pip install apify-client
Set APIFY_TOKEN to your Apify token (never hard-code it).
Store page: https://apify.com/omnilertlab/usaspending-federal-awards
Pricing: $0.00005 per run start + $0.002 per result item.
"""

import os

from apify_client import ApifyClient

RUN_INPUT = {
    "awardType": "contracts",
    "endDate": "",
    "deduplicate": False,
    "maxResults": 5,
    "search": "",
    "startDate": "2026-01-01"
}

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("omnilertlab/usaspending-federal-awards").call(run_input=RUN_INPUT)
print("Run:", run["id"], run["status"])
items = client.dataset(run["defaultDatasetId"]).list_items().items
print(f"Got {len(items)} items:")
for item in items:
    print(item)
