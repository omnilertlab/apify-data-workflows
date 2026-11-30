// Starter: Grants.gov Grant Opportunities (omnilertlab/grants-gov-opportunities).
//
// Runs the paid Apify Actor with its default input and prints the results.
// Requires: npm install apify-client
// Set APIFY_TOKEN to your Apify token (never hard-code it).
// Store page: https://apify.com/omnilertlab/grants-gov-opportunities
// Pricing: $0.00005 per run start + $0.001 per result item.

const { ApifyClient } = require('apify-client');

const RUN_INPUT = {
  "agency": "",
  "closingWithinDays": 0,
  "includeDetails": true,
  "deduplicate": false,
  "keyword": "",
  "maxResults": 5,
  "onlyNew": false,
  "oppStatus": "posted"
};

(async () => {
    const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
    const run = await client.actor('omnilertlab/grants-gov-opportunities').call({ runInput: RUN_INPUT });
    console.log('Run:', run.id, run.status);
    const { items } = await client.dataset(run.defaultDatasetId).listItems();
    console.log(`Got ${items.length} items:`);
    console.log(items);
})();
