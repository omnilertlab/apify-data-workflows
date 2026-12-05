# Clinical Trials Studies & Recruiting Monitor

Fetch public clinical trial studies — NCT id, title, sponsor, phase, status, dates, conditions, locations — from the official public government API (clinicaltrials.gov). No key, no login, HTTP/JSON only, 256 MB. One result-item event ($0.002) per validated study saved.

- **Apify Store:** https://apify.com/omnilertlab/clinicaltrials-studies
- **Pricing (Pay-Per-Event):** $0.00005 per run start + **$0.002 per result item** saved. You only pay for validated results — never for empty runs or errors.
- **Source:** official public government API. No API key, no login, no paywall.

## Default input

Click **Start** on the Store page with the prefilled defaults, or use this input:

```json
{
  "maxResults": 5,
  "overallStatus": "any",
  "queryTerm": "diabetes",
  "studyType": "any",
  "deduplicate": false
}
```

Set `deduplicate` to `true` to skip studies already returned on an earlier run (named Key-Value Store `seen-clinicaltrials`, 30-day retention) — skipped studies cost nothing, and each saved item carries `deduplicated: true`.

**Run summary (v0.3.0):** every run also writes one compact `run-summary` record (`recordType: 'run-summary'`) to the Actor's default Key-Value Store under key `RUN_SUMMARY` — `runStartedAt`, `query`, `itemsSaved`, `itemsSkippedDedup`, `hitsExamined`, `chargeLimitReached`, `countsByOverallStatus` (top 5), `topSponsors` (top 5, `{name, count}`), `newestCompletionDate` — computed from that run's saved items only. Fetch it via `GET /v2/key-value-stores/{defaultKeyValueStoreId}/records/RUN_SUMMARY`, or with the Apify Client `client.key_value_store(storeId).get_record('RUN_SUMMARY')`, or the MCP `get-key-value-store-record` tool with key `RUN_SUMMARY`. The dataset holds only uniform study rows by default; only with input `includeSummaryInDataset: true` is the summary also appended as the last dataset item (never charged, never counts toward `maxResults`).

## Sample dataset

`sample-dataset.json` + `sample-dataset.csv` hold 5 real studies from live run `hXXxjZ9Yno1hu5dg8` (2026-12-05, default input, `queryTerm: "diabetes"`) — real output, not mock data. Use them to test a parser, a dashboard, or the alert workflow below without spending a run. 0 of the 5 studies is `RECRUITING` (3 `COMPLETED`, 1 `ACTIVE_NOT_RECRUITING`, 1 `UNKNOWN`), so the alert filter fires zero times on this sample — that is the correct behaviour, stated in the guide. Total enrollment across the 5 studies: 843.

## Problem-first guide

`GUIDE-newly-recruiting-trials.md` — the B2B job (newly recruiting studies for a watched condition), the exact daily-monitor input, signal-field meanings, and a worked example from the live run above, including the honest reads: the registry's free-text search is a relevance search, not a strict condition filter, and a 2009-completed study can surface as "new" when its record was recently updated.

## Alert workflow

`n8n-workflow-alert.json` runs the Actor daily at 08:30 with the guide's monitor input (`queryTerm: "diabetes"`, `deduplicate: true`, `maxResults: 5`), keeps only `overallStatus == "RECRUITING"` studies, and posts one Slack message per day listing them (NCT id, title, sponsor, conditions, link). Zero recruiting studies posts nothing. Replace `https://hooks.slack.com/services/YOUR/WEBHOOK/URL` with your Slack incoming-webhook URL and set `APIFY_TOKEN` before activating; edit the "Filter high-value items" node to change the filter. The filter was node-tested against the real sample (keeps 0/5, posts nothing) and a mixed input with a real recruiting fixture (NCT07083882, verified still `RECRUITING` on the public ClinicalTrials.gov API) — keeps exactly that row.

## Files in this folder

- `GUIDE-newly-recruiting-trials.md` — problem-first guide: newly recruiting studies for a watched condition, with the exact daily-monitor input and a worked example from live run `hXXxjZ9Yno1hu5dg8`.
- `n8n-workflow-alert.json` — import into n8n: daily 08:30 recruiting-trials Slack alert (see above).
- `sample-dataset.json` — 5 real studies from live run `hXXxjZ9Yno1hu5dg8` (2026-12-05).
- `sample-dataset.csv` — the same 5 studies as CSV (identical NCT ids, statuses, enrollments).

- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
