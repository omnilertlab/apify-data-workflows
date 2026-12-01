# US Federal Spending & Contract Awards

Fetch US federal contract and grant awards — recipient, amount, agency, period of performance — from the official public government API (api.usaspending.gov). No key, no login, HTTP/JSON only, 256 MB. One result-item event ($0.002) per validated award saved.

- **Apify Store:** https://apify.com/omnilertlab/usaspending-federal-awards
- **Pricing (Pay-Per-Event):** $0.00005 per run start + **$0.002 per result item** saved. You only pay for validated results — never for empty runs or errors.
- **Source:** official public government API. No API key, no login, no paywall.

## Default input

Click **Start** on the Store page with the prefilled defaults, or use this input:

```json
{
  "awardType": "contracts",
  "endDate": "",
  "deduplicate": false,
  "maxResults": 5,
  "search": "",
  "startDate": "2026-01-01"
}
```

Set `deduplicate: true` to skip awards already returned on an earlier run (named Key-Value Store `seen-usaspending`, 30-day retention) — skipped awards cost nothing and a daily scheduled run returns zero duplicates. Each item carries `deduplicated: true` when it passed the store check.

**Entity matching (v0.4.0):** every item carries `recipientNameNormalized` next to the verbatim `recipientName`, so the same recipient matches across runs even when the source spells it differently (`GENERAL ELECTRIC COMPANY` → `general electric`).

**New-vendor signal (v0.5.0):** every item also carries `vendorStatus` — `'new-vendor'`, `'returning-vendor'`, or `'unknown'`. A recipient absent from the Actor's 30-day recipient history (same Key-Value Store, record `recipients`) is `new-vendor`; a recipient seen on an earlier run is `returning-vendor`. Honest wording: `new-vendor` means the recipient has not appeared in any earlier run within the 30-day history window — the first run after install marks every recipient `new-vendor` (baseline run).

**Run summary record (v0.6.0):** every run ends with one compact `run-summary` record as the last dataset item (`recordType: 'run-summary'`, see the second object in `sample-output.json`), so n8n/Make/webhook users can alert without parsing the full dataset. It is pushed with no event name, so it is never charged; it does not count toward `maxResults`, is never deduplicated, and never enters the dedup Key-Value Store. Fields: `runStartedAt`, `awardType`, `windowStart` / `windowEnd`, `itemsSaved`, `itemsSkippedDedup`, `chargeLimitReached`, `countsByVendorStatus`, `countsByAwardType` (top 5), `topRecipients` (top 5 `{name, count}`), `totalObligatedUsd`, `newestAwardDate` — all computed from that run's saved items only.

## Files in this folder

- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
