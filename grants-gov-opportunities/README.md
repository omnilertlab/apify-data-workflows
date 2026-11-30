# Grants.gov Grant Opportunities

Find US federal grant opportunities — new grants, closing-soon deadlines, award ceiling and floor, eligibility — from the official public Grants.gov API. No key, no login, HTTP/JSON only, 256 MB. One result-item event ($0.001) per validated opportunity saved.

- **Apify Store:** https://apify.com/omnilertlab/grants-gov-opportunities
- **Pricing (Pay-Per-Event):** $0.00005 per run start + **$0.001 per result item** saved. You only pay for validated results — never for empty runs or errors.
- **Source:** official public government API. No API key, no login, no paywall.

## Default input

Click **Start** on the Store page with the prefilled defaults, or use this input:

```json
{
  "agency": "",
  "closingWithinDays": 0,
  "includeDetails": true,
  "deduplicate": false,
  "keyword": "",
  "maxResults": 5,
  "onlyNew": false,
  "oppStatus": "posted"
}
```

## Files in this folder

- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
