# SEC EDGAR Filings & 8-K Signals

Fetch public SEC EDGAR filings (8-K, 10-K, 10-Q and more) for any US-listed ticker, direct from the official SEC JSON endpoints. No API key, no login, no paywall — HTTP/JSON only, 256 MB RAM. One result-item event ($0.002) is charged per validated filing saved.

- **Apify Store:** https://apify.com/omnilertlab/sec-edgar-filings
- **Pricing (Pay-Per-Event):** $0.00005 per run start + **$0.002 per result item** saved. You only pay for validated results — never for empty runs or errors.
- **Source:** official public government API. No API key, no login, no paywall.

## Default input

Click **Start** on the Store page with the prefilled defaults, or use this input:

```json
{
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
}
```

Set `deduplicate: true` to skip filings already returned on an earlier run (named Key-Value Store `seen-sec-edgar`, 30-day retention) — skipped filings cost nothing and a daily scheduled run returns zero duplicates. Each item carries `deduplicated: true` when it passed the store check.

**Run summary (v0.3.0):** every run also writes one compact `run-summary` record (`recordType: 'run-summary'`) to the Actor's default Key-Value Store under key `RUN_SUMMARY` — `runStartedAt`, `query`, `itemsSaved`, `itemsSkippedDedup`, `hitsExamined`, `chargeLimitReached`, `countsByFilingType` (top 5), `topTickers` (top 5, `{ticker, count}`), `newestFilingDate` — computed from that run's saved items only. Fetch it via `GET /v2/key-value-stores/{defaultKeyValueStoreId}/records/RUN_SUMMARY`, or with the Apify Client `client.key_value_store(storeId).get_record('RUN_SUMMARY')`, or the MCP `get-key-value-store-record` tool with key `RUN_SUMMARY`. The dataset holds only uniform filing rows by default; only with input `includeSummaryInDataset: true` is the summary also appended as the last dataset item (never charged, never counts toward `maxFilings`).

## Files in this folder

- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
