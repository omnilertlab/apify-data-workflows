# Never miss a new 8-K from your watchlist

**The job:** you follow a watchlist of US-listed companies — as an
investor, an analyst, or a seller tracking your customers. The filings
that matter between scheduled earnings are the 8-Ks: the SEC's
material-event report. A company files an 8-K when something
unexpected and material happens — a leadership change, a material
agreement, results released early, a bankruptcy — and it has to file
within four business days of the event. A 10-Q tells you what happened
last quarter; an 8-K tells you what happened this week. This guide
shows how to turn new 8-Ks on your watchlist into one short morning
alert with the SEC EDGAR Filings & 8-K Signals Actor ([Apify
Store](https://apify.com/omnilertlab/sec-edgar-filings),
`omnilertlab/sec-edgar-filings`, $0.002 per filing saved).

No API key, no login, no paywall: the Actor reads the official public
SEC EDGAR JSON endpoints and returns one dataset item per filing,
newest first. Every item carries the filing type, the filing and report
dates, and the `items` field — the 8-K item numbers that say what the
filing is about (see below) — plus direct links to the filing itself.

## The exact input to use

Daily monitor — new 8-Ks from a five-ticker watchlist, no repeats:

```json
{
  "deduplicate": true,
  "endDate": "",
  "filingTypes": ["8-K"],
  "maxFilings": 5,
  "startDate": "",
  "tickers": ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL"]
}
```

What each piece does:

- `tickers` — your watchlist, up to 10 tickers per run. Swap in your
  own: `["TSLA", "META", "JPM"]`, or a single ticker. Pick one ticker
  per company — `GOOGL` and `GOOG` are both Alphabet, and the Actor
  already dedups by accession number across tickers, so listing both
  buys you nothing.
- `filingTypes: ["8-K"]` — the single most important setting for
  this job: only material-event filings are saved. 10-Qs and 10-Ks are
  scheduled and predictable — you already know when they land — so
  they stay out of the alert feed. Widen it to `["8-K", "10-Q"]` if
  you also want quarterly results in the same feed; the alert filter
  below still keeps only 8-Ks unless you edit it.
- `deduplicate: true` — skips filings already returned on an earlier
  run (Key-Value Store `seen-sec-edgar`, 30-day retention). Skipped
  filings cost nothing, so a daily run returns only genuinely new
  8-Ks. The scan also stops after `maxFilings` consecutive
  already-seen filings, so the daily run stays fast and cheap once
  the baseline is built.
- `maxFilings: 5` — the maximum filings saved per ticker, and the
  cost cap: at most 5 result-item charges per ticker per run. With
  five tickers that is 25 charges worst case — in practice a ticker
  files at most one or two 8-Ks in a day, and `deduplicate` means
  most mornings return zero.
- `startDate` / `endDate` — a filing-date window in `YYYY-MM-DD`,
  e.g. `"startDate": "2026-01-01"`. Leave both empty for this job:
  the daily monitor wants whatever is newest, and `deduplicate`
  already guarantees you only see each filing once.
- `includeSummaryInDataset: false` (default) — the run summary lives
  in the Actor's default Key-Value Store under key `RUN_SUMMARY`, and
  the dataset holds only uniform filing rows. Leave it off unless you
  want the summary appended as the last dataset item.

## What each signal field means

| Field | Meaning for your watchlist |
|---|---|
| `filingType` | `8-K` on every row in this feed. The alert keeps exactly these rows — the filter is the gate if you later widen `filingTypes` to include 10-Qs or 10-Ks. |
| `items` | The 8-K item numbers, comma-separated — this is the signal. `5.02` = departure / appointment of directors or officers (a leadership change — read it first). `8.01` = other events (anything material that has no dedicated item). `2.02` = results of operations (earnings released early). `1.01` = entry into a material definitive agreement. `9.01` = financial statements and exhibits — almost always attached alongside another item, not news on its own. |
| `filingDate` | When the 8-K was filed with the SEC, `YYYY-MM-DD`. An 8-K must be filed within four business days of the event, so a fresh `filingDate` means fresh news. |
| `reportDate` | The date of the event the filing reports (the period end or event date). The gap between `reportDate` and `filingDate` is the filing lag — usually a few days. |
| `ticker` / `companyName` / `cik` | Who filed. `companyName` comes verbatim from EDGAR, so some names arrive in ALL CAPS (`MICROSOFT CORP`) and some in title case (`Apple Inc.`) — that is the source's spelling, not a bug in the Actor. |
| `accessionNumber` | The stable EDGAR ID for the filing. `deduplicate` keys on it, so the same filing is never returned twice even if two of your tickers resolve to the same company. |
| `filingUrl` / `primaryDocumentUrl` | The EDGAR filing index page and the filing document itself. The Actor returns filing metadata, not the filing text — open `primaryDocumentUrl` to read what actually happened. |
| `size` / `isXBRL` | The primary document's size in bytes and whether it carries XBRL data. A large 8-K with exhibits is usually an 8.01 with attachments; a small one is usually a short 5.02 notice. |
| `sourceUrl` | The EDGAR submissions feed the filing came from (`https://data.sec.gov/submissions/CIK….json`). |
| `deduplicated` | `true` when the item passed the dedup store check. |

## Worked example, end to end

Real run `uaZy3TkcKE4tH0DXW`, 2026-12-05, monitor input with
`maxFilings: 1` and `deduplicate: false` — one latest 8-K per
ticker, so the sample is exactly five rows (the guide's monitor
input uses `maxFilings: 5` + `deduplicate: true`, which returns the
same five rows on a fresh watchlist and then only new 8-Ks from the
second daily run). 37 filings examined, 5 saved, all 5 `8-K`. The
full rows are in `sample-dataset.json` / `sample-dataset.csv` in
this folder.

**The signal: five new 8-Ks across a five-ticker watchlist — two of
them leadership changes, and one filed yesterday.**

- **AMZN — filed 2026-12-04, 1 day ago** — "AMAZON COM INC",
  report date 2026-12-01, items `8.01,9.01`. The freshest filing in
  the run: an "other events" 8-K with exhibits, filed yesterday.
  Open the primary document to see what the event was — the metadata
  alone does not say.
- **NVDA — filed 2026-11-23** — report date 2026-11-22, items
  `5.02,9.01`. A 5.02 is a leadership change — a director or officer
  departed or was appointed — so this is the row to read first after
  AMZN. The 9.01 is just the attached exhibits.
- **GOOGL — filed 2026-11-24** — report date 2026-11-24, items
  `8.01,9.01`. Same-day filing and event date: an "other events"
  8-K, filed the day it happened.
- **AAPL — filed 2026-11-09** — report date 2026-11-05, items
  `8.01,9.01`. Four days between event and filing — inside the
  four-business-day rule, and the oldest filing in this sample.
- **MSFT — filed 2026-11-05** — report date 2026-11-04, items
  `5.02`. The second leadership change in the run, and the only row
  with no 9.01 exhibits — a short notice, not a document bundle.

Two honest reads that matter: **three of the five rows are 8.01s** —
"other events" is the catch-all item, so the metadata tells you
something material happened but not what; the filing itself is the
second click, and the alert links straight to it. And **8-Ks are
rare** — five tickers produced five filings spanning a full month
(2026-11-05 to 2026-12-04), so most mornings this alert posts
nothing. That is the design, not a failure: a quiet morning means no
material event on your watchlist, and the run still cost almost
nothing because `deduplicate` skipped everything already seen.

## Automate it: the alert workflow

Import `n8n-workflow-alert.json` into n8n. It runs daily at 08:30,
calls the Actor with the monitor input above (`filingTypes: ["8-K"]`,
`deduplicate`, `maxFilings: 5`, five-ticker watchlist), keeps only
`filingType === "8-K"` rows, and posts one Slack message per morning
with the matches. Zero matches posts nothing.

Before activating: set the `APIFY_TOKEN` environment variable (or an
n8n HTTP Header Auth credential) and replace the placeholder Slack
webhook URL (`https://hooks.slack.com/services/YOUR/WEBHOOK/URL`) with
your own incoming webhook. Never commit a token or webhook URL.

Against the real 2026-12-05 run above, the filter keeps 5 of the 5
rows — verified by running the filter code against
`sample-dataset.json` in Node. A run with no 8-K rows (for example a
run widened to 10-Qs only) posts nothing.

Prefer the summary over the rows? Fetch the `RUN_SUMMARY` record from
the run's default Key-Value Store (`GET /v2/key-value-stores/{storeId}/
records/RUN_SUMMARY`) for `itemsSaved`, `countsByFilingType`,
`topTickers` and `newestFilingDate` — no need to loop over the
filings. On this run it reads `itemsSaved: 5`,
`countsByFilingType: { "8-K": 5 }`,
`topTickers: [{ "ticker": "AAPL", "count": 1 }, { "ticker": "AMZN",
"count": 1 }, { "ticker": "GOOGL", "count": 1 }, { "ticker": "MSFT",
"count": 1 }, { "ticker": "NVDA", "count": 1 }]`,
`newestFilingDate: "2026-12-04"`, `hitsExamined: 37`.

## What it costs

Pay-Per-Event: $0.00005 per run start + **$0.002 per filing saved**.
The daily monitor above costs at most 25 × $0.002 + $0.00005 ≈
**$0.05/day**, about **$1.53/month if every single day returned 25
new 8-Ks** — which never happens, because a ticker files at most one
or two 8-Ks in a day and `deduplicate` skips repeats (free). In
practice the daily monitor costs **$0.00–0.01/day**: the sample run
saved 5 filings for about $0.01, and a quiet morning with zero new
8-Ks costs only the $0.00005 run start. Empty runs and errors are
never charged.

## Limits, stated plainly

- The first run after install is a baseline: every ticker's latest
  8-K is new and `deduplicate` has nothing to compare against. The
  zero-duplicate feed starts from the second daily run.
- `deduplicate` keeps seen accession numbers for 30 days only; a
  filing first seen more than 30 days ago can be returned again if
  it still matches — in practice the consecutive-seen stop ends the
  scan long before that matters.
- The Actor returns filing metadata, not filing text. The `items`
  field tells you what kind of event it is, but the substance is in
  the filing itself — open `primaryDocumentUrl` (linked in every
  alert line) to read it.
- An 8.01 ("other events") is a catch-all: the metadata cannot tell
  you what happened, only that something material did. Treat 8.01
  rows as "open the filing", not as a verdict.
- EDGAR data lags real publication by minutes to hours, and the
  four-business-day filing rule means an 8-K can land up to four
  business days after the event — the alert catches the filing, not
  the event itself.
- Unknown tickers are skipped with a warning and never charged; at
  most 10 tickers per run. If your morning looks empty, widen
  `filingTypes` toward 10-Q, add tickers, or set a `startDate` to
  sweep a longer window — and remember the filter still keeps only
  8-Ks unless you edit it.
