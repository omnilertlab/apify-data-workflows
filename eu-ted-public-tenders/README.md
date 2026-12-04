# EU Public Tenders & Contract Awards Monitor

Fetch EU public procurement notices — calls for tender and contract awards, buyer, deadline, estimated value — from the official public government API (api.ted.europa.eu). No key, no login, HTTP/JSON only, 256 MB. One result-item event ($0.002) per validated notice saved.

- **Apify Store:** https://apify.com/omnilertlab/eu-ted-public-tenders
- **Pricing (Pay-Per-Event):** $0.00005 per run start + **$0.002 per result item** saved. You only pay for validated results — never for empty runs or errors.
- **Source:** official public government API. No API key, no login, no paywall.

## Default input

Click **Start** on the Store page with the prefilled defaults, or use this input:

```json
{
  "buyerCountry": "",
  "cpvCode": "",
  "deduplicate": false,
  "maxResults": 5,
  "noticeType": "any",
  "searchTerm": "software"
}
```

Set `deduplicate: true` to skip tenders already returned on an earlier run (named Key-Value Store `seen-eu-ted`, 30-day retention) — skipped tenders cost nothing and a daily scheduled run returns zero duplicates. Each item carries `deduplicated: true` when it passed the store check.

**Entity matching (v0.4.0):** every item carries `buyerNameNormalized` next to the verbatim `buyerName`, so the same buyer matches across runs even when TED spells it differently (`Siemens AG` → `siemens`; `ENEL S.p.A.` → `enel`).

**Deadline urgency signal (v0.5.0):** every item carries `deadlineUrgency` — `'urgent'` (deadline 0–7 days away), `'soon'` (8–30 days), `'standard'` (more than 30 days), `'closed'` (deadline already passed), or `'unknown'` (no usable deadline). Computed from the item's `deadline` vs the run date (today, UTC) by pure date arithmetic — no extra API calls. Note `deadline` is the first of possibly several lot deadlines.

**Run summary (v0.6.0):** every run also writes one compact `run-summary` record (`recordType: 'run-summary'`) to the Actor's default Key-Value Store under key `RUN_SUMMARY` — `runStartedAt`, `query`, `itemsSaved`, `itemsSkippedDedup`, `hitsExamined`, `chargeLimitReached`, `countsByDeadlineUrgency`, `countsByNoticeType` (top 5), `topBuyers` (top 5, `{name, count}`), `totalEstimatedValue`, `newestPublicationDate` — computed from that run's saved items only. Fetch it via `GET /v2/key-value-stores/{defaultKeyValueStoreId}/records/RUN_SUMMARY`, or with the Apify Client `client.key_value_store(storeId).get_record('RUN_SUMMARY')`, or the MCP `get-key-value-store-record` tool with key `RUN_SUMMARY`. The dataset holds only uniform tender-notice rows by default; only with input `includeSummaryInDataset: true` is the summary also appended as the last dataset item (never charged, never counts toward `maxResults`).

## Sample dataset

`sample-dataset.json` holds 5 real tender notices from live run `hBDMD9Nt4grG4heQ8` (2026-12-04, monitor input: `searchTerm: "software"`, `noticeType: "competition"`, `onlyNew`, `sinceDays: 7`) — real output, not mock data. Use it to test a parser, a dashboard, or the alert workflow below without spending a run. This sample holds 2 `soon` + 2 `standard` + 1 `unknown` urgencies, so the alert filter keeps the 2 `soon` tenders (ITDZ Berlin, deadline 2026-12-21; Haridus- ja Noorteamet, deadline 2026-12-14). `sample-dataset.csv` holds the same 5 rows. See `GUIDE-closing-soon-eu-tenders.md` for the full worked example.

## Alert workflow

`n8n-workflow-alert.json` runs the Actor daily at 08:30 with the monitor input (`competition`, `onlyNew`, `deduplicate`, `maxResults: 25`), keeps only `deadlineUrgency == "urgent"` **or** `"soon"` tenders (closing within 30 days), and posts one Slack message per day listing them (title, buyer, deadline, source link). Zero matches posts nothing. An urgent-only filter posts nothing on most mornings and fires too late to prepare a bid — that is why this workflow also alerts on `soon`. Replace `https://hooks.slack.com/services/YOUR/WEBHOOK/URL` with your Slack incoming-webhook URL and set `APIFY_TOKEN` before activating; edit the "Filter high-value items" node to change the filter.

## Plug-and-play

Copy, paste, run — 5 software tenders. The Store page carries the same section (v0.6.1+).

```json
{"searchTerm": "software", "noticeType": "any", "maxResults": 5}
```

- **Python / Node.js:** `starter.py` / `starter.js` in this folder (set `APIFY_TOKEN`, run the file).
- **cURL:** `POST https://api.apify.com/v2/acts/omnilertlab~eu-ted-public-tenders/run-sync-get-dataset-items?token=<redacted>` with the input above.
- **MCP:** hosted `https://mcp.apify.com/?tools=omnilertlab/eu-ted-public-tenders`, or the local server in `mcp-config.json`.

## Files in this folder

- `GUIDE-closing-soon-eu-tenders.md` — problem-first guide: the B2B job (find EU calls for tender closing soon), the exact daily-monitor input, what each signal field means, and a worked example from the real 2026-12-04 run.
- `n8n-workflow-alert.json` — import into n8n: daily 08:30 closing-soon Slack alert (see above).
- `sample-dataset.json` / `sample-dataset.csv` — 5 real tender notices from live run `hBDMD9Nt4grG4heQ8` (2026-12-04), 2 `soon` + 2 `standard` + 1 `unknown`. Same rows in both files.

- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
