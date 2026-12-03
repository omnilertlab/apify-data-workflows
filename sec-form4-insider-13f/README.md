# SEC Form 4 Insider Trades & 13F Holdings

Form 4 insider trades (owner, shares, price, buy/sell) and 13F-HR holdings filings (manager, quarter, holdings, total value) for US tickers, direct from the official public SEC API. No key, no login — HTTP/JSON only, 256 MB RAM. $0.002 per signal saved.

- **Apify Store:** https://apify.com/omnilertlab/sec-form4-insider-13f
- **Pricing (Pay-Per-Event):** $0.00005 per run start + **$0.002 per result item** saved. You only pay for validated results — never for empty runs or errors.
- **Source:** official public government API. No API key, no login, no paywall.

## Default input

Click **Start** on the Store page with the prefilled defaults, or use this input:

```json
{
  "endDate": "",
  "include13F": true,
  "includeForm4": true,
  "deduplicate": false,
  "maxResults": 5,
  "startDate": "",
  "tickers": [
    "AAPL"
  ]
}
```

Set `deduplicate: true` to skip filings already returned on an earlier run (named Key-Value Store `seen-form4-13f`, 30-day retention) — skipped filings cost nothing and a daily scheduled run returns zero duplicates. Each item carries `deduplicated: true` when it passed the store check.

Each item also carries `companyNameNormalized` next to the verbatim `companyName`, and 13F items carry `managerNameNormalized` next to the verbatim `managerName` — lowercase, `&` → ` and `, punctuation stripped, leading `the` dropped, trailing legal suffixes (`llc`, `inc`, `corp`, …) stripped — so the same company or fund manager matches across runs (`"Apple Inc."` → `"apple"`; `"Berkshire Hathaway Inc"` → `"berkshire hathaway"`).

Every item also carries `insiderSignal`, computed per ticker from the Form 4 items saved in that run for the ticker: `cluster-buy` (2+ distinct buyers, buys outweigh sales), `cluster-sell` (2+ distinct sellers, sales outweigh buys), `mixed` (buyers and sellers but no cluster), `single-buy` / `single-sell` (one insider, one direction), `neutral` (no buy/sell rows in the run's items for the ticker, e.g. only grants), `not-applicable` on 13F items. It is a per-run signal, not a full-history scan — a run returning one sale reports `single-sell` even if earlier runs saw buys.

Every run also writes one `run-summary` record (`recordType: "run-summary"`) to the Actor's default Key-Value Store under key `RUN_SUMMARY` — per-signal and per-ticker counts, buy/sell totals, newest filing date — so n8n / Make / webhook users can alert without parsing the full dataset. It is never charged, does not count toward `maxResults`, is not deduplicated, and is written on success, 0-item, and charge-cap runs alike (never on invalid input). The dataset holds only uniform signal rows by default; the summary appears in the dataset as the last item only when you set `includeSummaryInDataset: true`. Fetch the summary from the KVS with the Apify API (`GET /v2/key-value-stores/{defaultKeyValueStoreId}/records/RUN_SUMMARY`), the Apify Client (`client.keyValueStore(storeId).getRecord("RUN_SUMMARY")`), or the MCP `get-key-value-store-record` tool with key `RUN_SUMMARY`.

## Files in this folder

- `GUIDE-insider-cluster-signals.md` — problem-first guide: the B2B job (spot insider buying/selling clusters on your watchlist), the exact daily-monitor input, what each signal field means, and a worked example from the real 2026-12-01 run.
- `n8n-workflow-alert.json` — import into n8n: runs the Actor daily at 08:30 with `onlyNew` + `deduplicate` on a 5-ticker watchlist, keeps only `insiderSignal === "cluster-buy"` or `"cluster-sell"` rows, and posts one Slack alert. Zero matches posts nothing. Set `APIFY_TOKEN` and replace the placeholder Slack webhook URL first.
- `sample-dataset.json` / `sample-dataset.csv` — 5 real AAPL insider sales from live cloud run `xacge1dUWJNukOO8o` (2026-12-01), $53,449,941.26 total sold, all cluster-sell across 3 distinct sellers. Same rows in both files.
- `n8n-workflow.json` — import into n8n: runs the Actor daily at 09:00 and fetches the results. Set your Apify token in the `APIFY_TOKEN` environment variable (never commit a token).
- `mcp-config.json` — hosted Apify MCP server URL plus a local MCP server config for Claude Desktop / any MCP client.
- `starter.py` — Python starter using `apify-client`. Set `APIFY_TOKEN` and run `python starter.py`.
- `starter.js` — Node.js starter using `apify-client`. Set `APIFY_TOKEN` and run `node starter.js`.
- `sample-output.json` — a real verified output example from the Actor's README.
