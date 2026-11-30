# SEC EDGAR Filings & 8-K Signals

Fetch public SEC EDGAR filings (8-K, 10-K, 10-Q and more) for any US-listed ticker, direct from the official SEC JSON endpoints. No API key, no login, no paywall — HTTP/JSON only, 256 MB RAM. One result-item event ($0.002) is charged per validated filing saved.

- **Apify Store:** https://apify.com/omnilertlab/sec-edgar-filings
- **Pricing (Pay-Per-Event):** $0.00005 per run start + **$0.002 per result item** saved. You only pay for validated results — never for empty runs or errors.
- **Source:** official public government API. No API key, no login, no paywall.

## Default input

Click **Start** on the Store page with the prefilled defaults, or use this input:

```json
{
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
}
```

## Files in this folder

- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
