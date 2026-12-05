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

**Run summary (v0.3.0):** every run also writes one compact `run-summary` record (`recordType: 'run-summary'`) to the Actor's default Key-Value Store under key `RUN_SUMMARY` — `runStartedAt`, `query`, `itemsSaved`, `itemsSkippedDedup`, `hitsExamined`, `chargeLimitReached`, `countsByAgency` (top 5), `countsByOppStatus` (top 5), `totalAwardCeilingUsd`, `newestCloseDate` — computed from that run's saved items only. Fetch it via `GET /v2/key-value-stores/{defaultKeyValueStoreId}/records/RUN_SUMMARY`, or with the Apify Client `client.key_value_store(storeId).get_record('RUN_SUMMARY')`, or the MCP `get-key-value-store-record` tool with key `RUN_SUMMARY`. The dataset holds only uniform opportunity rows by default; only with input `includeSummaryInDataset: true` is the summary also appended as the last dataset item (never charged, never counts toward `maxResults`).

## Sample dataset

`sample-dataset.json` holds 5 real grant opportunities from live run `eKkDelLVNuGWfYBVH` (2026-12-05, monitor input: `closingWithinDays: 30`, `oppStatus: "posted"`) — real output, not mock data. Use it to test a parser, a dashboard, or the alert workflow below without spending a run. All 5 are `closingSoon: true` (closes 2026-12-09 to 2026-12-30), total award ceiling $178,641,116 — so the alert filter keeps all 5. `sample-dataset.csv` holds the same 5 rows. See `GUIDE-closing-soon-grants.md` for the full worked example.

## Alert workflow

`n8n-workflow-alert.json` runs the Actor daily at 08:30 with the monitor input (`closingWithinDays: 30`, `deduplicate`, `maxResults: 25`), keeps only `closingSoon === true` grants (closing within 30 days), and posts one Slack message per day listing them (title, agency, close date, days left, award ceiling, source link). Zero matches posts nothing. Replace `https://hooks.slack.com/services/YOUR/WEBHOOK/URL` with your Slack incoming-webhook URL and set `APIFY_TOKEN` before activating; edit the "Filter high-value items" node to change the filter.

## Files in this folder

- `GUIDE-closing-soon-grants.md` — problem-first guide: the B2B job (find federal grants closing soon), the exact daily-monitor input, what each signal field means, and a worked example from the real 2026-12-05 run.
- `n8n-workflow-alert.json` — import into n8n: daily 08:30 closing-soon Slack alert (see above).
- `sample-dataset.json` / `sample-dataset.csv` — 5 real grant opportunities from live run `eKkDelLVNuGWfYBVH` (2026-12-05), all `closingSoon: true`, total award ceiling $178,641,116. Same rows in both files.

- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
