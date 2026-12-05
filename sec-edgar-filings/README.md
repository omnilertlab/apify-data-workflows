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

## Sample dataset

`sample-dataset.json` holds 5 real 8-K filings from live run `uaZy3TkcKE4tH0DXW` (2026-12-05, monitor input: `filingTypes: ["8-K"]`, `maxFilings: 1`, `deduplicate: false` — one latest 8-K per watchlist ticker) — real output, not mock data. Use it to test a parser, a dashboard, or the alert workflow below without spending a run. All 5 are `8-K` (filed 2026-11-05 to 2026-12-04, newest AMZN 2026-12-04) — so the alert filter keeps all 5. `sample-dataset.csv` holds the same 5 rows. See `GUIDE-new-8k-filings.md` for the full worked example.

## Alert workflow

`n8n-workflow-alert.json` runs the Actor daily at 08:30 with the monitor input (`filingTypes: ["8-K"]`, `deduplicate`, `maxFilings: 5`, tickers AAPL / MSFT / NVDA / AMZN / GOOGL), keeps only `filingType === "8-K"` filings, and posts one Slack message per day listing them (ticker, company, filing date, report date, 8-K item numbers, filing link). Zero matches posts nothing. Replace `https://hooks.slack.com/services/YOUR/WEBHOOK/URL` with your Slack incoming-webhook URL and set `APIFY_TOKEN` before activating; edit the "Filter high-value items" node to change the filter.

## Files in this folder

- `GUIDE-new-8k-filings.md` — problem-first guide: never miss a new 8-K from your watchlist (exact monitor input, signal-field meanings, worked example from live run `uaZy3TkcKE4tH0DXW`).
- `n8n-workflow-alert.json` — import into n8n: runs the Actor daily at 08:30 and posts only new 8-K filings to Slack. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `sample-dataset.json` / `sample-dataset.csv` — 5 real 8-K filings from live run `uaZy3TkcKE4tH0DXW` (2026-12-05).
- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
