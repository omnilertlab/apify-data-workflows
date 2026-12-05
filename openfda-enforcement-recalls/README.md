# FDA Enforcement Recalls — Drug, Food & Device Monitor

Fetch public FDA enforcement (recall) records for drugs, food, and devices, direct from the official public government API (api.fda.gov). No API key, no login, no paywall — HTTP/JSON only, 256 MB RAM. One result-item event ($0.002) is charged per validated recall saved.

- **Apify Store:** https://apify.com/omnilertlab/openfda-enforcement-recalls
- **Pricing (Pay-Per-Event):** $0.00005 per run start + **$0.002 per result item** saved. You only pay for validated results — never for empty runs or errors.
- **Source:** official public government API. No API key, no login, no paywall.

## Default input

Click **Start** on the Store page with the prefilled defaults, or use this input:

```json
{
  "category": "drug",
  "classification": "",
  "deduplicate": false,
  "endDate": "",
  "maxResults": 5,
  "search": "",
  "startDate": "",
  "status": ""
}
```

Set `deduplicate` to `true` for a zero-duplicate daily feed: the Actor skips recall records already returned on an earlier run (named Key-Value Store `seen-openfda`, 30-day retention) at no charge, and each saved item carries `deduplicated: true`.

**Run summary (v0.3.0):** every run also writes one compact `run-summary` record (`recordType: 'run-summary'`) to the Actor's default Key-Value Store under key `RUN_SUMMARY` — `runStartedAt`, `query`, `itemsSaved`, `itemsSkippedDedup`, `hitsExamined`, `chargeLimitReached`, `countsByClassification` (`Class I` / `Class II` / `Class III` — all three keys always present), `topRecallingFirms` (top 5, `{name, count}`), `newestReportDate` — computed from that run's saved items only. Fetch it via `GET /v2/key-value-stores/{defaultKeyValueStoreId}/records/RUN_SUMMARY`, or with the Apify Client `client.key_value_store(storeId).get_record('RUN_SUMMARY')`, or the MCP `get-key-value-store-record` tool with key `RUN_SUMMARY`. The dataset holds only uniform recall rows by default; only with input `includeSummaryInDataset: true` is the summary also appended as the last dataset item (never charged, never counts toward `maxResults`).

## Sample dataset

`sample-dataset.json` + `sample-dataset.csv` hold the same 5 real recall
records from live run `goFGf32K8gfTYeskQ` (2026-12-05, default input,
`category: "drug"`) — real output, not mock data. Use them to test a parser,
a dashboard, or the alert workflow below without spending a run. All 5
records in this sample are `Class II`, so the alert filter matches nothing
on it — on live runs it fires only for `Class I` recalls, the most serious
classification. Note the feed had not moved since the previous sample
(2026-12-02): the newest report date is still 20261125 — the FDA
drug-enforcement feed publishes in batches, and no new drug recalls were
reported Dec 2–5. See the [guide](GUIDE-class-i-recall-watch.md) for the
worked example.

## Alert workflow

`n8n-workflow-alert.json` runs the Actor daily at 08:30 with the monitor
input from the [guide](GUIDE-class-i-recall-watch.md) (`category: "drug"`,
`deduplicate: true`, `maxResults: 5`), keeps only `classification == "Class I"`
recalls, and posts one Slack message per day listing them (recall number, firm,
product, reason). Zero Class I recalls posts nothing. Replace
`https://hooks.slack.com/services/YOUR/WEBHOOK/URL` with your Slack
incoming-webhook URL and set `APIFY_TOKEN` before activating; edit the
"Filter high-value items" node to change the filter. The workflow's
`runInput` matches the guide's monitor input exactly, and the filter was
node-tested against the real sample (keeps 0 of 5 Class II rows) and a mixed
input with a real Class I fixture (keeps exactly that row).

## Files in this folder

- `GUIDE-class-i-recall-watch.md` — problem-first guide: the Class I recall watch job, the exact daily-monitor input, what each signal field means, and a worked example from live run `goFGf32K8gfTYeskQ` (2026-12-05).
- `n8n-workflow-alert.json` — import into n8n: daily 08:30 Class I recall Slack alert (see above).
- `sample-dataset.json` — 5 real recall records from live run `goFGf32K8gfTYeskQ` (2026-12-05).
- `sample-dataset.csv` — the same 5 rows as CSV.

- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
