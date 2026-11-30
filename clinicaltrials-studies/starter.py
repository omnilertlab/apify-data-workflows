"""Starter: ClinicalTrials.gov Study & Sponsor Tracker (omnilertlab/clinicaltrials-studies).

Runs the paid Apify Actor with its default input and prints the results.
Requires: pip install apify-client
Set APIFY_TOKEN to your Apify token (never hard-code it).
Store page: https://apify.com/omnilertlab/clinicaltrials-studies
Pricing: $0.00005 per run start + $0.002 per result item.
"""

import os

from apify_client import ApifyClient

RUN_INPUT = {
    "maxResults": 5,
    "overallStatus": "any",
    "queryTerm": "diabetes",
    "studyType": "any",
    "deduplicate": False
}

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("omnilertlab/clinicaltrials-studies").call(run_input=RUN_INPUT)
print("Run:", run["id"], run["status"])
items = client.dataset(run["defaultDatasetId"]).list_items().items
print(f"Got {len(items)} items:")
for item in items:
    print(item)
