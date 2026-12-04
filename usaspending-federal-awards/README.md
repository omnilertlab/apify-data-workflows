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

**Run summary record (v0.7.0):** every run writes one compact `run-summary` record to the Actor's default Key-Value Store under key `RUN_SUMMARY`, so n8n/Make/webhook users can alert without parsing the full dataset — fetch it with `GET /v2/key-value-stores/{defaultKeyValueStoreId}/records/RUN_SUMMARY`, or the Apify Client `client.keyValueStore(storeId).getRecord('RUN_SUMMARY')`, or the MCP `get-key-value-store-record` tool with key `RUN_SUMMARY`. The dataset now holds only uniform award rows by default (see `sample-output.json` — the trailing run-summary object was removed); the summary is appended to the dataset as the last item only when the opt-in input `includeSummaryInDataset` is `true`. It is written on success, 0-items runs, and charge-cap stops — never on invalid-input exits. The optional dataset append is pushed with no event name, so it is never charged; it does not count toward `maxResults`, is never deduplicated, and never enters the dedup Key-Value Store. Fields: `runStartedAt`, `awardType`, `windowStart` / `windowEnd`, `itemsSaved`, `itemsSkippedDedup`, `chargeLimitReached`, `countsByVendorStatus`, `countsByAwardType` (top 5), `topRecipients` (top 5 `{name, count}`), `totalObligatedUsd`, `newestAwardDate` — all computed from that run's saved items only.

## Files in this folder

- `GUIDE-new-vendor-awards.md` — problem-first guide: the B2B job (find companies that just won their first federal contract), the exact daily-monitor input, what each signal field means, and a worked example from the real 2026-12-04 run.
- `n8n-workflow-alert.json` — import into n8n: runs the Actor daily at 08:30 with `onlyNew` + `deduplicate`, keeps only `vendorStatus === "new-vendor"` rows, and posts one Slack alert. Zero matches posts nothing. Set `APIFY_TOKEN` and replace the placeholder Slack webhook URL first.
- `sample-dataset.json` / `sample-dataset.csv` — 5 real contract awards from live cloud run `gdyVqd98AgtSfMYfD` (2026-12-04), $1,814,003,715.71 total obligated, all new-vendor. Same rows in both files.
- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
