# Federal Register Rules & Notices Monitor

Track public US federal rulemaking — rules, proposed rules, notices and presidential documents — direct from the official public government API (federalregister.gov). No key, no login, no paywall — HTTP/JSON only, 256 MB RAM. One result-item event ($0.002) is charged per validated document saved.

- **Apify Store:** https://apify.com/omnilertlab/federal-register-rulemaking
- **Pricing (Pay-Per-Event):** $0.00005 per run start + **$0.002 per result item** saved. You only pay for validated results — never for empty runs or errors.
- **Source:** official public government API. No API key, no login, no paywall.

## Default input

Click **Start** on the Store page with the prefilled defaults, or use this input:

```json
{
  "agency": "",
  "documentType": "any",
  "deduplicate": false,
  "maxResults": 5,
  "searchTerm": "artificial intelligence"
}
```

Set `deduplicate` to `true` for a zero-duplicate daily feed: documents already returned on an earlier run are skipped free (named Key-Value Store `seen-federal-register`, 30-day retention) and each saved item carries `deduplicated: true`.

**Run summary (v0.3.0):** every run also writes one compact `run-summary` record (`recordType: 'run-summary'`) to the Actor's default Key-Value Store under key `RUN_SUMMARY` — `runStartedAt`, `query`, `itemsSaved`, `itemsSkippedDedup`, `hitsExamined`, `chargeLimitReached`, `countsByType` (top 5), `topAgencies` (top 5, `{name, count}`), `newestPublicationDate` — computed from that run's saved items only. Fetch it via `GET /v2/key-value-stores/{defaultKeyValueStoreId}/records/RUN_SUMMARY`, or with the Apify Client `client.key_value_store(storeId).get_record('RUN_SUMMARY')`, or the MCP `get-key-value-store-record` tool with key `RUN_SUMMARY`. The dataset holds only uniform document rows by default; only with input `includeSummaryInDataset: true` is the summary also appended as the last dataset item (never charged, never counts toward `maxResults`).

## Sample dataset

`sample-dataset.json` holds 5 real final rules from live run `1JsBcuqXwgCWrD05F` (2026-12-05, monitor input `documentType: "RULE"` + `deduplicate: false`, all agencies, no search term) — real output, not mock data. Use it to test a parser, a dashboard, or the alert workflow below without spending a run. All 5 documents are final `Rule`s published 2026-12-07 (the Monday issue, listed by the API over the weekend), 2 of them from Homeland Security. The worked example is in `GUIDE-new-final-rules.md` in this folder. The previous sample (run `cvUNyDLHPXBp4pUqQ`, 2026-12-02, `searchTerm: "artificial intelligence"`, 1 of 5 a final Rule) is superseded by this one.

## Alert workflow

`n8n-workflow-alert.json` runs the Actor daily at 08:30 with the monitor input (`documentType: "RULE"`, `deduplicate: true`, `maxResults: 5`, all agencies, no search term), keeps only `type == "Rule"` documents (final rules), and posts one Slack message per day listing them (document number, title, agency, publication date, link). Zero new rules posts nothing. Replace `https://hooks.slack.com/services/YOUR/WEBHOOK/URL` with your Slack incoming-webhook URL and set `APIFY_TOKEN` before activating; edit the "Filter high-value items" node to change the filter. The filter keeps 5/5 rows on the sample dataset (the input already restricts to final rules — the filter is the gate if you widen `documentType` to `any`).

## Plug-and-play

Copy, paste, run — 5 Federal Register documents about artificial intelligence. The Store page carries the same section (v0.2.2+).

```json
{"searchTerm": "artificial intelligence", "documentType": "any", "maxResults": 5}
```

- **Python / Node.js:** `starter.py` / `starter.js` in this folder (set `APIFY_TOKEN`, run the file).
- **cURL:** `POST https://api.apify.com/v2/acts/omnilertlab~federal-register-rulemaking/run-sync-get-dataset-items?token=<redacted>` with the input above.
- **MCP:** hosted `https://mcp.apify.com/?tools=omnilertlab/federal-register-rulemaking`, or the local server in `mcp-config.json`.

## Files in this folder

- `GUIDE-new-final-rules.md` — problem-first guide: never miss a new final rule (monitor input, signal fields, worked example from live run `1JsBcuqXwgCWrD05F`).
- `n8n-workflow-alert.json` — import into n8n: daily 08:30 new-rules Slack alert (see above).
- `sample-dataset.json` — 5 real final rules from live run `1JsBcuqXwgCWrD05F` (2026-12-05).
- `sample-dataset.csv` — the same 5 rows as CSV (identical document numbers, types, dates).

- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
