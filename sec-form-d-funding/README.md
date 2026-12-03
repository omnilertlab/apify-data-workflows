# SEC Form D Funding Leads

Newly funded US startups and private placements (Form D / D-A) direct from the official public SEC API. Issuer, amount sold, industry, state, executives — no key, no login, HTTP/JSON+XML only, 256 MB RAM. $0.002 per funding lead saved.

- **Apify Store:** https://apify.com/omnilertlab/sec-form-d-funding
- **Pricing (Pay-Per-Event):** $0.00005 per run start + **$0.002 per result item** saved. You only pay for validated results — never for empty runs or errors.
- **Source:** official public government API. No API key, no login, no paywall.

## Default input

Click **Start** on the Store page with the prefilled defaults, or use this input:

```json
{
  "searchTerm": "",
  "includeAmendments": true,
  "state": "",
  "industryGroup": "",
  "minAmountSoldUsd": 0,
  "onlyNew": false,
  "deduplicate": false,
  "maxResults": 5,
  "startDate": "",
  "endDate": ""
}
```

Set `deduplicate: true` to skip filings already returned on an earlier run (named Key-Value Store `seen-form-d`, 30-day retention) — skipped filings cost nothing and a daily scheduled run returns zero duplicates. Each item carries `deduplicated: true` when it passed the store check.

Each item also carries `issuerNameNormalized` next to the verbatim `issuerName` — lowercase, `&` → ` and `, punctuation stripped, leading `the` dropped, trailing legal suffixes (`llc`, `inc`, `corp`, …) stripped — so the same issuer matches across runs (`"Public Impact Partners, LLC"` → `"public impact partners"`).

Each item also carries `raisingHistory` — `'first-time'`, `'repeat'`, or `'unknown'`. After a filing is parsed, the Actor fetches the issuer's submissions feed (`https://data.sec.gov/submissions/CIK{cik10}.json`) and counts `filings.recent` entries whose form is `D` or `D/A` and whose accession number differs from the current filing's: one or more priors → `'repeat'`, none → `'first-time'`, feed unreadable → `'unknown'` (never guessed). One fetch per unique CIK per run; the count covers the recent EDGAR submissions feed (up to 1,000 most recent filings), so it is a signal, not a complete filing history.

Every run also writes one compact `run-summary` record (`recordType: 'run-summary'`) to the Actor's default Key-Value Store under key `RUN_SUMMARY` — `runStartedAt`, `windowStart`/`windowEnd`, `itemsSaved`, `itemsSkippedDedup`, `hitsExamined`, `chargeLimitReached`, `countsByRaisingHistory`, `countsByIndustryGroup` (top 5), `topIssuers` (top 5, `{name, count}`), `totalAmountSoldUsd`, `newestFilingDate` — computed from that run's saved items only. Fetch it via `GET /v2/key-value-stores/{defaultKeyValueStoreId}/records/RUN_SUMMARY`, or with the Apify Client `client.key_value_store(storeId).get_record('RUN_SUMMARY')`, or the MCP `get-key-value-store-record` tool with key `RUN_SUMMARY`. The dataset holds only uniform funding-lead rows by default; only with input `includeSummaryInDataset: true` is the summary also appended as the last dataset item (never charged, never counts toward `maxResults`).

## Files in this folder

- `GUIDE-find-funded-startups.md` — problem-first guide: the B2B job (find newly funded US startups to pitch this week), the exact daily-monitor input, what each signal field means, and a worked example from the real 2026-12-01 run.
- `n8n-workflow-alert.json` — import into n8n: runs the Actor daily at 08:30 with `onlyNew` + `deduplicate` + `minAmountSoldUsd: 1000000`, keeps only `raisingHistory === "first-time"` rows with $1M+ sold, and posts one Slack alert. Zero matches posts nothing. Set `APIFY_TOKEN` and replace the placeholder Slack webhook URL first.
- `sample-dataset.json` / `sample-dataset.csv` — 5 real funding leads from live cloud run `wGycOL9cCQ6x9GcMK` (2026-12-01), $9,582,516 total sold, all first-time. Same rows in both files.
- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
