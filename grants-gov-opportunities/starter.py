"""Starter: Grants.gov Grant Opportunities (omnilertlab/grants-gov-opportunities).

Runs the paid Apify Actor with its default input and prints the results.
Requires: pip install apify-client
Set APIFY_TOKEN to your Apify token (never hard-code it).
Store page: https://apify.com/omnilertlab/grants-gov-opportunities
Pricing: $0.00005 per run start + $0.001 per result item.
"""

import os

from apify_client import ApifyClient

RUN_INPUT = {
    "agency": "",
    "closingWithinDays": 0,
    "includeDetails": true,
    "deduplicate": false,
    "keyword": "",
    "maxResults": 5,
    "onlyNew": false,
    "oppStatus": "posted"
}

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("omnilertlab/grants-gov-opportunities").call(run_input=RUN_INPUT)
print("Run:", run["id"], run["status"])
items = client.dataset(run["defaultDatasetId"]).list_items().items
print(f"Got {len(items)} items:")
for item in items:
    print(item)
