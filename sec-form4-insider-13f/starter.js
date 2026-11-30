// Starter: SEC Form 4 Insider Trades & 13F Holdings (omnilertlab/sec-form4-insider-13f).
//
// Runs the paid Apify Actor with its default input and prints the results.
// Requires: npm install apify-client
// Set APIFY_TOKEN to your Apify token (never hard-code it).
// Store page: https://apify.com/omnilertlab/sec-form4-insider-13f
// Pricing: $0.00005 per run start + $0.002 per result item.

const { ApifyClient } = require('apify-client');

const RUN_INPUT = {
  "endDate": "",
  "include13F": true,
  "includeForm4": true,
  "deduplicate": false,
  "maxResults": 5,
  "startDate": "",
  "tickers": [
    "AAPL"
  ]
};

(async () => {
    const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
    const run = await client.actor('omnilertlab/sec-form4-insider-13f').call({ runInput: RUN_INPUT });
    console.log('Run:', run.id, run.status);
    const { items } = await client.dataset(run.defaultDatasetId).listItems();
    console.log(`Got ${items.length} items:`);
    console.log(items);
})();
