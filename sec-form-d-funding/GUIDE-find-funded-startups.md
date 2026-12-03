# Find newly funded US startups to pitch this week

**The job:** you sell to startups — software, services, recruiting, legal, banking,
office space, anything a company buys right after it raises money. The moment a
private company closes a round it files a **Form D** with the SEC. This guide
shows how to turn those filings into a short, fresh pitch list every morning
with the SEC Form D Funding Leads Actor
([Apify Store](https://apify.com/omnilertlab/sec-form-d-funding),
`omnilertlab/sec-form-d-funding`, $0.002 per lead saved).

No API key, no login, no paywall: the Actor reads the official public SEC EDGAR
full-text index and parses each filing's `primary_doc.xml`. One dataset item per
filing, newest first.

## The exact input to use

Daily monitor — new filings only, no repeats, $1M+ sold:

```json
{
  "searchTerm": "",
  "includeAmendments": true,
  "state": "",
  "industryGroup": "",
  "minAmountSoldUsd": 1000000,
  "onlyNew": true,
  "deduplicate": true,
  "maxResults": 25,
  "startDate": "",
  "endDate": "",
  "includeSummaryInDataset": false
}
```

What each piece does:

- `onlyNew: true` — monitor mode: only filings from the last 7 days. This is
  what makes the list "this week" instead of "the last 30 days".
- `deduplicate: true` — skips filings already returned on an earlier run
  (Key-Value Store `seen-form-d`, 30-day retention). Skipped filings cost
  nothing, so a daily run returns zero duplicates.
- `minAmountSoldUsd: 1000000` — only issuers that actually sold $1M or more.
  Applied after each filing is parsed.
- `maxResults: 25` — also caps what one run can cost: at most 25 result-item
  charges per run.
- `includeSummaryInDataset: false` (default) — the run summary lives in the
  Actor's default Key-Value Store under key `RUN_SUMMARY`, and the dataset
  holds only uniform funding-lead rows. Leave it off unless you want the
  summary appended as the last dataset item.

Narrow it further when you have a territory or niche:

- `state: "CA"` — only issuers operating in California (2-letter code:
  `DE`, `CA`, `NY`, `TX`, …). Empty means any state.
- `industryGroup: "Technology"` — substring match on the filing's industry
  group, e.g. `"Pooled Investment Fund"`, `"Technology"`, `"Biotechnology"`.
- `searchTerm: "Acme"` — full-text search over filings, e.g. an issuer name.

## What each signal field means

| Field | Meaning for your pitch list |
|---|---|
| `raisingHistory` | `'first-time'` = this issuer has no earlier Form D / D-A in its recent EDGAR submissions feed — a brand-new raise, the best pitch timing. `'repeat'` = it has raised before (serial raiser, track record). `'unknown'` = the submissions feed could not be read; never guessed. The count covers the recent feed only (up to 1,000 filings), so it is a signal, not a complete filing history. |
| `totalAmountSoldUsd` | Cash actually sold so far. This is the "how much money do they have" number. |
| `totalOfferingAmountUsd` / `totalOfferingAmountRaw` | The round's target size. When the filing says `"Indefinite"`, the numeric field is `0` and the raw string keeps `"Indefinite"`. |
| `totalRemainingUsd` | Offering minus sold — how much of the round is still open. |
| `investorsCount` | Investors already in. 1 investor = likely a single lead investor; 13–18 = a broader round. |
| `minimumInvestmentUsd` | Cheapest ticket in the round. |
| `dateOfFirstSale` | When money first changed hands. A first sale 2–3 weeks before the filing date means the round closed recently and the company is spending now. |
| `executives` | First 3 related persons, `"Name (Relationship)"` — your outreach names. Street addresses and phone numbers are never emitted. |
| `issuerNameNormalized` | Lowercased, punctuation/suffix-stripped issuer name (`"Public Impact Partners, LLC"` → `"public impact partners"`), so the same issuer matches across runs even when filings spell it differently. |
| `filingDate` / `filingUrl` | When the filing hit EDGAR, and the link to it. |
| `deduplicated` | `true` when the item passed the dedup store check. |

## Worked example, end to end

Real run `wGycOL9cCQ6x9GcMK`, 2026-12-01, default input, 5 leads.
All 5 filed on 2026-12-01, all `raisingHistory: "first-time"`, total sold
**$9,582,516**. The full rows are in `sample-dataset.json` /
`sample-dataset.csv` in this folder.

**The pitch target: BLINKTV INC.** Filed 2026-12-01, first sale 2026-11-16 —
two weeks earlier, so the round is fresh and the money is in hand. Offering
$2,500,000, sold $2,500,000 (fully sold), 1 investor, minimum investment $0
(no minimum stated). Business Services, Burbank, CA. Executive officer:
THOMAS COLBOURNE. That is the whole pitch in one row: a Burbank services
company that just banked $2.5M from a single investor — call the named officer
this week, while the raise is still news.

The other rows in the same run:

- **ADAR1 Ventures I (BVI), LP** — $5,350,000 sold, 13 investors, Austin, TX,
  Pooled Investment Fund, first sale 2026-11-16. Offering size `"Indefinite"`,
  so `totalOfferingAmountUsd` is 0 and the raw field keeps the word. A fund,
  not an operating startup — pitch it only if you sell to funds.
- **Rambler Bloomington Holdco LLC** — $1,732,516 sold, 18 investors,
  Bloomington, IN, Other Real Estate, first sale 2026-08-19. Older first sale,
  broad investor base.
- **Montagu EVG SCSp** — $0 sold, offering `"Indefinite"`, 0 investors,
  Senningerberg (issuer state `N4`, a non-US code). Filed but nothing sold
  yet — not a pitch target today.
- **Brandon Hospitality Investments, LLC** — $0 sold against a $4,400,000
  offering, 0 investors, Lake City, FL. Filed, round open, no sales yet —
  watch it, don't pitch it.

Two honest reads that matter: **`totalAmountSoldUsd: 0` means nothing sold yet
at filing time, not "no raise"** — the offering can still be live. And
**`raisingHistory: "first-time"` is a signal from the recent submissions
feed**, not a guarantee the issuer never filed before.

## Automate it: the alert workflow

Import `n8n-workflow-alert.json` into n8n. It runs daily at 08:30, calls the
Actor with the monitor input above (`onlyNew`, `deduplicate`,
`minAmountSoldUsd: 1000000`, `maxResults: 25`), keeps only
`raisingHistory === "first-time"` rows with `totalAmountSoldUsd >= 1000000`,
and posts one Slack message per morning with the matches. Zero matches posts
nothing.

Before activating: set the `APIFY_TOKEN` environment variable (or an n8n HTTP
Header Auth credential) and replace the placeholder Slack webhook URL
(`https://hooks.slack.com/services/YOUR/WEBHOOK/URL`) with your own incoming
webhook. Never commit a token or webhook URL.

Against the real 2026-12-01 run above, the filter keeps 3 of the 5 rows
(ADAR1, BLINKTV, Rambler) and drops the two $0-sold filings — verified by
running the filter code against `sample-dataset.json` in Node.

Prefer the summary over the rows? Fetch the `RUN_SUMMARY` record from the
run's default Key-Value Store (`GET /v2/key-value-stores/{storeId}/records/
RUN_SUMMARY`) for `itemsSaved`, `totalAmountSoldUsd`,
`countsByRaisingHistory`, `countsByIndustryGroup` (top 5), `topIssuers`
(top 5) and `newestFilingDate` — no need to loop over the leads.

## What it costs

Pay-Per-Event: $0.00005 per run start + **$0.002 per funding lead saved**.
The daily monitor above costs at most 25 × $0.002 + $0.00005 ≈ **$0.05/day**,
about **$1.50/month if every single day returned 25 new $1M+ leads**. In
practice it costs far less: `deduplicate` skips repeats (free) and most days
have only a handful of new filings. Empty runs and errors are never charged.

## Limits, stated plainly

- Form D issuers are mostly private companies — there is no ticker input;
  discovery is by full-text search and date range, not by company ticker.
- Only the first 3 executive names are kept per filing.
- The SEC search index returns at most 10,000 hits per query; very broad date
  ranges are capped by the API itself — narrow the window or add a
  `searchTerm` / `state` filter for full coverage.
- `industryGroup` and `minAmountSoldUsd` are applied after each filing
  document is parsed, so heavily filtered runs may examine more filings than
  they return.
- A small number of filings have a malformed or missing `primary_doc.xml` and
  are skipped with a warning, never charged.
- `deduplicate` keeps seen accession numbers for 30 days only; a filing first
  seen more than 30 days ago can be returned again if it still matches.
