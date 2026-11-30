// Starter: SEC EDGAR Filings & 8-K Signals (omnilertlab/sec-edgar-filings).
//
// Runs the paid Apify Actor with its default input and prints the results.
// Requires: npm install apify-client
// Set APIFY_TOKEN to your Apify token (never hard-code it).
// Store page: https://apify.com/omnilertlab/sec-edgar-filings
// Pricing: $0.00005 per run start + $0.002 per result item.

const { ApifyClient } = require('apify-client');

const RUN_INPUT = {
  "deduplicate": false,
  "endDate": "",
  "filingTypes": [
    "8-K",
    "10-Q"
  ],
  "maxFilings": 5,
  "startDate": "",
  "tickers": [
    "AAPL"
  ]
};

(async () => {
    const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
    const run = await client.actor('omnilertlab/sec-edgar-filings').call({ runInput: RUN_INPUT });
    console.log('Run:', run.id, run.status);
    const { items } = await client.dataset(run.defaultDatasetId).listItems();
    console.log(`Got ${items.length} items:`);
    console.log(items);
})();
