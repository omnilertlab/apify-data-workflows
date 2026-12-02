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

## Files in this folder

- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
