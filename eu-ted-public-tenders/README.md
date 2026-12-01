# EU TED Public Tenders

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

## Files in this folder

- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
