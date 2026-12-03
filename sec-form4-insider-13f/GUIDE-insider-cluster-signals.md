# Spot insider buying and selling clusters on your watchlist

**The job:** you follow a list of tickers — your portfolio, your competitors,
your next trade. Insiders (officers, directors, 10% owners) must file a
**Form 4** with the SEC within two business days of trading their own
company's stock. One insider selling is noise — it is often a pre-planned
sale. Two or more insiders selling the same ticker in the same week is a
**cluster**, and clusters are the signal worth waking up for. This guide
shows how to turn Form 4 filings into one short morning alert with the SEC
Form 4 Insider Trades & 13F Holdings Actor
([Apify Store](https://apify.com/omnilertlab/sec-form4-insider-13f),
`omnilertlab/sec-form4-insider-13f`, $0.002 per signal saved).

No API key, no login, no paywall: the Actor reads the official public SEC
EDGAR submissions feed for each ticker and parses each filing's `form4.xml`.
One dataset item per transaction, newest first. The same Actor also reads
quarterly 13F-HR holdings filings (fund managers, quarter, holdings, total
value) — see the limits section for why the daily alert below leaves 13F off.

## The exact input to use

Daily monitor — your watchlist, new filings only, no repeats, clusters only:

```json
{
  "tickers": ["AAPL", "MSFT", "NVDA", "AMZN", "META"],
  "includeForm4": true,
  "include13F": false,
  "onlyNew": true,
  "sinceDays": 7,
  "deduplicate": true,
  "maxResults": 25,
  "startDate": "",
  "endDate": "",
  "includeSummaryInDataset": false
}
```

What each piece does:

- `tickers` — your watchlist. Replace the five above with the tickers you
  actually follow. The Actor accepts any valid US ticker; the default input
  is `["AAPL"]` only.
- `onlyNew: true` + `sinceDays: 7` — monitor mode: only filings from the
  last 7 days. This is what makes the alert "this week" instead of "the
  last 30 days".
- `deduplicate: true` — skips filings already returned on an earlier run
  (Key-Value Store `seen-form4-13f`, 30-day retention). Skipped filings cost
  nothing, so a daily run returns zero duplicates.
- `include13F: false` — 13F-HR filings are quarterly holdings snapshots,
  not timely trade signals, and they carry `insiderSignal: "not-applicable"`.
  Leave 13F off the daily alert; run the Actor's default input
  (`include13F: true`) separately once a quarter for holdings.
- `maxResults: 25` — also caps what one run can cost: at most 25 result-item
  charges per run.
- `includeSummaryInDataset: false` (default) — the run summary lives in the
  Actor's default Key-Value Store under key `RUN_SUMMARY`, and the dataset
  holds only uniform signal rows. Leave it off unless you want the summary
  appended as the last dataset item.

Narrow it further when you want a date window instead of monitor mode:

- `startDate` / `endDate` (`"YYYY-MM-DD"`) — a fixed filing-date window.
  Ignored while `onlyNew` is on.
- `sinceDays: 30` — widen the monitor window from 7 to 30 days.

## What each signal field means

| Field | Meaning for your watchlist |
|---|---|
| `insiderSignal` | The per-ticker signal, computed from the Form 4 items saved **in that run** for the ticker: `'cluster-buy'` = 2+ distinct buyers and buys outweigh sales; `'cluster-sell'` = 2+ distinct sellers and sales outweigh buys; `'mixed'` = buyers and sellers but no cluster; `'single-buy'` / `'single-sell'` = one insider, one direction; `'neutral'` = no buy/sell rows in the run's items for the ticker (e.g. only grants); `'not-applicable'` on 13F items. A cluster is the alert; a single is context. |
| `transactionType` / `transactionCode` | `'Sale'` (`S`) or `'Purchase'` (`P`), plus grants (`A`), option exercises (`M`) and other codes. The signal counts buys vs sales only. |
| `transactionValueUsd` | `shares` × `pricePerShare` — the dollar size of that one transaction. Add the run's rows per ticker for the cluster's total. |
| `sharesOwnedAfter` | What the insider still holds after the trade. A seller keeping 1M+ shares is trimming; a seller down to a few thousand is exiting. |
| `reportingOwner` / `ownerTitle` / `isOfficer` / `isDirector` | Who traded and their role (`COO`, `SVP, GC and Government Affairs`, …). A director-only sale reads differently from the COO and the GC selling together. |
| `transactionDate` / `filingDate` | When the trade happened and when the filing hit EDGAR. Form 4 is due within two business days, so the gap is normally 0–2 days — check it; a stale filing is old news. |
| `companyNameNormalized` / `managerNameNormalized` | Lowercased, punctuation/suffix-stripped names (`"Apple Inc."` → `"apple"`), so the same company or fund manager matches across runs even when filings spell it differently. |
| `managerName` / `reportQuarter` / `holdingsCount` / `totalValueUsd` | 13F-only fields (fund manager, quarter, number of holdings, total portfolio value). Empty on Form 4 rows. |
| `deduplicated` | `true` when the item passed the dedup store check. |

## Worked example, end to end

Real run `xacge1dUWJNukOO8o`, 2026-12-01, default input (`tickers:
["AAPL"]`, 5 signals). All 5 rows are AAPL Form 4 sales, all
`insiderSignal: "cluster-sell"`, total sold **$53,449,941.26** across 3
distinct sellers. The full rows are in `sample-dataset.json` /
`sample-dataset.csv` in this folder.

**The signal: AAPL cluster-sell.** Three Apple insiders sold in the same
two-week window, filings 2026-11-18 to 2026-11-30:

- **Khan Sabih, COO** — 55,000 shares on 2026-11-25 @ $349.38 =
  $19,215,900, then another 55,000 on 2026-11-27 @ $356.26 =
  $19,594,300. Two sales, $38,810,200 combined, still holding 1,010,919
  shares after the second sale. The COO selling twice in three days is the
  heaviest row in the cluster.
- **Newstead Jennifer, SVP, GC and Government Affairs** — 2,398 shares on
  2026-11-17 @ $352.77 = $845,942.46, then 2,398 more on 2026-11-24 @
  $347.56 = $833,448.88. Smaller tickets ($1,679,391.34 combined), 22,802
  shares left after the second sale — a trim, not an exit.
- **Levinson Arthur D, Director** — 36,792 shares on 2026-11-16 @ $352.26
  = $12,960,349.92, still holding 3,662,784 shares after. A director
  selling $13M while keeping 3.6M shares.

That is the whole read in one cluster: the COO, the general counsel, and a
director all sold AAPL within 11 days, $53.4M between them, and all three
kept the bulk of their holdings. It is a "someone should look at this"
signal, not a verdict — insider sales are often pre-planned (Rule 10b5-1)
and Apple insiders sell regularly. What makes it worth the alert is the
clustering: three sellers, one ticker, one window.

Two honest reads that matter: **`insiderSignal` is a per-run signal, not a
full-history scan** — a run returning one sale reports `single-sell` even if
earlier runs saw buys, and a cluster needs its sellers inside the same run.
And **a sale is not a prediction** — check `sharesOwnedAfter` and whether
the sales repeat before treating any cluster as a call.

## Automate it: the alert workflow

Import `n8n-workflow-alert.json` into n8n. It runs daily at 08:30, calls the
Actor with the monitor input above (`onlyNew`, `deduplicate`, 5-ticker
watchlist, `maxResults: 25`), keeps only `insiderSignal === "cluster-buy"`
or `"cluster-sell"` rows, and posts one Slack message per morning with the
matches. Zero matches posts nothing.

Before activating: set the `APIFY_TOKEN` environment variable (or an n8n HTTP
Header Auth credential) and replace the placeholder Slack webhook URL
(`https://hooks.slack.com/services/YOUR/WEBHOOK/URL`) with your own incoming
webhook. Never commit a token or webhook URL.

Against the real 2026-12-01 run above, the filter keeps all 5 rows (all
`cluster-sell`) — verified by running the filter code against
`sample-dataset.json` in Node. A run with only single-insider rows posts
nothing.

Prefer the summary over the rows? Fetch the `RUN_SUMMARY` record from the
run's default Key-Value Store (`GET /v2/key-value-stores/{storeId}/records/
RUN_SUMMARY`) for `itemsSaved`, `countsBySignal`, `countsByTicker`,
`totalBuyValueUsd`, `totalSellValueUsd` and `newestFilingDate` — no need to
loop over the transactions.

## What it costs

Pay-Per-Event: $0.00005 per run start + **$0.002 per signal saved**. The
daily monitor above costs at most 25 × $0.002 + $0.00005 ≈ **$0.05/day**,
about **$1.50/month if every single day returned 25 new cluster signals**.
In practice it costs far less: `deduplicate` skips repeats (free), most days
have only a handful of new filings, and single-insider rows still cost
$0.002 each even though the alert drops them — the signal is computed from
the run's rows, so the run has to save them first. Empty runs and errors are
never charged.

## Limits, stated plainly

- Form 4 covers only officers, directors and 10% owners. It says nothing
  about what funds, analysts or the company itself are doing.
- The signal is computed per run, per ticker, from that run's saved items.
  A cluster split across two daily runs (sellers on different days) does not
  register as a cluster — widen `sinceDays` or raise `maxResults` if your
  watchlist is large.
- Form 4 is due within two business days of the trade, but late and amended
  filings (`4/A`) exist; `filingDate` is the date to trust, not the run date.
- Insider sales are often pre-planned under Rule 10b5-1 trading plans. A
  cluster is a prompt to look, not a sell signal on its own.
- 13F-HR filings are quarterly, up to 45 days stale, and carry
  `insiderSignal: "not-applicable"`. They answer "what do funds hold", not
  "what are insiders doing this week".
- `deduplicate` keeps seen accession numbers for 30 days only; a filing first
  seen more than 30 days ago can be returned again if it still matches.
