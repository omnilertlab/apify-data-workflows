# Find companies that just won their first federal contract

**The job:** you sell to companies that do federal work — or you watch
procurement for a living. A company that just won its first federal
contract is a warm lead: new budget, new buyer, new subcontracting needs,
and no incumbent supplier relationship yet. The US government publishes
every award on USAspending.gov, but the raw feed does not tell you which
recipients are new. This guide shows how to turn new federal awards into
one short morning alert with the US Federal Spending & Contract Awards
Actor ([Apify Store](https://apify.com/omnilertlab/usaspending-federal-awards),
`omnilertlab/usaspending-federal-awards`, $0.002 per award saved).

No API key, no login, no paywall: the Actor reads the official public
USAspending API and returns one dataset item per award, newest first. Every
item carries a `vendorStatus` signal — `'new-vendor'` when the recipient
has not appeared in any earlier run inside the Actor's 30-day recipient
history, `'returning-vendor'` when it has, `'unknown'` when the history
could not be checked.

## The exact input to use

Daily monitor — new federal contract winners only, no repeats:

```json
{
  "awardType": "contracts",
  "search": "",
  "onlyNew": true,
  "sinceDays": 7,
  "deduplicate": true,
  "maxResults": 25,
  "startDate": "2026-01-01",
  "endDate": "",
  "includeSummaryInDataset": false
}
```

What each piece does:

- `awardType: "contracts"` — definitive contracts, purchase orders,
  delivery orders and BPA calls. Switch to `"grants"`, `"loans"`,
  `"direct-payments"` or `"all"` when you want a different award family;
  the `vendorStatus` signal works the same way on all of them.
- `onlyNew: true` + `sinceDays: 7` — monitor mode: only awards the
  official API reports in the last 7 days. This is what makes the alert
  "this week" instead of "the last year".
- `deduplicate: true` — skips awards already returned on an earlier run
  (Key-Value Store `seen-usaspending`, 30-day retention). Skipped awards
  cost nothing, so a daily run returns zero duplicates.
- `maxResults: 25` — also caps what one run can cost: at most 25
  result-item charges per run.
- `search` — free-text keyword across recipient name and award
  description, e.g. `"cybersecurity"` or `"General Electric"`. Leave empty
  to watch every new contract.
- `startDate` / `endDate` — a fixed period-of-performance window. Ignored
  while `onlyNew` is on; the window then comes from `sinceDays`.
- `includeSummaryInDataset: false` (default) — the run summary lives in
  the Actor's default Key-Value Store under key `RUN_SUMMARY`, and the
  dataset holds only uniform award rows. Leave it off unless you want the
  summary appended as the last dataset item.

## What each signal field means

| Field | Meaning for your lead list |
|---|---|
| `vendorStatus` | `'new-vendor'` = the recipient is absent from the Actor's 30-day recipient history (same Key-Value Store, record `recipients`) — a first-time winner in this feed. `'returning-vendor'` = seen on an earlier run. `'unknown'` = the history could not be loaded. A new vendor is the alert; a returning vendor is context. |
| `awardAmount` | The obligated amount for this award record, in USD. Add the run's rows for the week's total. The biggest rows are usually multi-year contract ceilings, not a single payment — read them as contract size, not cash in hand. |
| `recipientName` / `recipientNameNormalized` | Who won, verbatim and normalized (lowercased, punctuation/suffix-stripped: `"THE BOEING COMPANY"` → `"boeing"`), so the same recipient matches across runs even when the source spells it differently. |
| `awardingAgency` / `awardingSubAgency` | Which agency is buying (Department of Defense, NASA, Department of State, …). Your pitch changes completely between a NASA propulsion contract and a VA facilities contract. |
| `description` | The award's own description — what was actually bought. This is the fastest way to tell a real lead from a contract vehicle or a modification. |
| `awardId` / `generatedInternalId` / `sourceUrl` | The stable award identifier and the USAspending.gov page for it. Use `sourceUrl` in the alert so a rep can open the award in one click. |
| `periodOfPerformanceStartDate` / `periodOfPerformanceCurrentEndDate` | When the work starts and (currently) ends. Empty on most contract rows — the source leaves PoP dates null on these records, so do not filter on them. |
| `awardType` | Empty on these contract rows: the source leaves Award Type blank on contracts, so the run summary's `countsByAwardType` shows `""` for them. Filter on the input `awardType` instead. |
| `deduplicated` | `true` when the item passed the dedup store check. |

## Worked example, end to end

Real run `gdyVqd98AgtSfMYfD`, 2026-12-04, monitor input
(`awardType: "contracts"`, `onlyNew`, `sinceDays: 7`, `maxResults: 5` —
run with `deduplicate: false`; the 5 awards were unseen, so
`deduplicate: true` would have returned the same 5 rows). Window
2026-11-27 to 2026-12-04. All 5 rows are `vendorStatus: "new-vendor"`,
total obligated **$1,814,003,715.71**. The full rows are in
`sample-dataset.json` / `sample-dataset.csv` in this folder.

**The signal: five first-time winners in one week, $1.81B between them.**

- **The Boeing Company — $1,340,720,376, NASA** — "INTERIM CRYOGENIC
  PROPULSION STAGE FOR SLS". The week's biggest award by an order of
  magnitude, and still a `new-vendor` row: Boeing had not appeared in the
  Actor's 30-day recipient history before this run. That is the honest
  limit of the signal in one line — see below.
- **Caddell Construction Co. (DE), LLC — $239,642,770.14, Department of
  State** — "DESIGN-BID-BUILD CONSTRUCTION SERVICES FOR THE ATHENS
  COMPOUND MAJOR REHAB IN GREECE". A quarter-billion-dollar overseas
  construction job: the kind of award that creates subcontracting work
  for years.
- **Teledyne Brown Engineering, Inc. — $213,886,024, NASA** — "LAUNCH
  VEHICLE/STAGES ADAPTER". Same agency as Boeing, same programme family
  (SLS launch hardware) — two NASA propulsion-adjacent awards in one
  week is a programme signal, not just two leads.
- **Duff & Phelps Investment Management Co — $19,449,041, Pension Benefit
  Guaranty Corporation** — "ASSET MANAGEMENT". A financial-services
  award, not hardware: the feed covers every agency, and the small rows
  are often the most actionable for a niche seller.
- **KMB Architects, Inc., P.S. — $305,504.57, Department of Veterans
  Affairs** — "CONTRACT FOR ARCHITECT-ENGINEER SERVICES UPGRADE BUILDING
  COMMUNICATION CLOSETS/SECURITY". The smallest row and the most
  concrete: a named facility job with a named scope, ready to research
  in one search.

That is the whole read in one week: two NASA launch-hardware awards
totalling $1.55B, a $240M State Department construction job in Athens, a
$19M asset-management award, and a $306K VA architect-engineer job — all
first-time winners in this feed.

Two honest reads that matter: **`new-vendor` means "not in the Actor's
30-day recipient history", not "never won a federal contract before"** —
Boeing has obviously won federal contracts before; it simply had not
appeared in any run of this Actor inside the 30-day window. Treat a
`new-vendor` row as "new to this feed, go and check", and verify a
recipient's real history on its USAspending page before pitching. And
**the first run after install marks every recipient `new-vendor`**
(baseline run) — the signal only becomes discriminating from the second
run on, once the history record has something to compare against.

## Automate it: the alert workflow

Import `n8n-workflow-alert.json` into n8n. It runs daily at 08:30, calls
the Actor with the monitor input above (`onlyNew`, `deduplicate`,
`maxResults: 25`), keeps only `vendorStatus === "new-vendor"` rows, and
posts one Slack message per morning with the matches. Zero matches posts
nothing.

Before activating: set the `APIFY_TOKEN` environment variable (or an n8n
HTTP Header Auth credential) and replace the placeholder Slack webhook URL
(`https://hooks.slack.com/services/YOUR/WEBHOOK/URL`) with your own
incoming webhook. Never commit a token or webhook URL.

Against the real 2026-12-04 run above, the filter keeps all 5 rows (all
`new-vendor`) — verified by running the filter code against
`sample-dataset.json` in Node. A run with only returning vendors posts
nothing.

Prefer the summary over the rows? Fetch the `RUN_SUMMARY` record from the
run's default Key-Value Store (`GET /v2/key-value-stores/{storeId}/records/
RUN_SUMMARY`) for `itemsSaved`, `countsByVendorStatus`, `topRecipients`,
`totalObligatedUsd` and the `windowStart` / `windowEnd` — no need to loop
over the awards. On this run it reads `itemsSaved: 5`,
`countsByVendorStatus: { new-vendor: 5 }`,
`totalObligatedUsd: 1814003715.71`.

## What it costs

Pay-Per-Event: $0.00005 per run start + **$0.002 per award saved**. The
daily monitor above costs at most 25 × $0.002 + $0.00005 ≈ **$0.05/day**,
about **$1.50/month if every single day returned 25 new awards**. In
practice it costs far less: `deduplicate` skips repeats (free), most days
have only a handful of new contracts, and returning-vendor rows still cost
$0.002 each even though the alert drops them — the signal is computed
from the run's rows, so the run has to save them first. Empty runs and
errors are never charged.

## Limits, stated plainly

- `new-vendor` is relative to the Actor's 30-day recipient history, not
  to a recipient's lifetime federal record. A household name can show up
  as `new-vendor` the first time it appears in this feed. Always verify
  on the award's USAspending page.
- The first run after install is a baseline: every recipient is
  `new-vendor`. The signal sharpens from the second daily run on.
- `deduplicate` keeps seen award IDs for 30 days only; an award first
  seen more than 30 days ago can be returned again if it still matches.
- Period-of-performance dates are null on most contract rows in the
  source; `newestAwardDate` in the run summary is empty for the same
  reason. The `onlyNew` window is the reliable recency signal, not PoP
  dates.
- `awardType` is blank on contract rows in the source, so
  `countsByAwardType` in the summary shows `""` — filter by the input
  `awardType`, not by the output field.
- USAspending data lags the real award by days to weeks, and the 7-day
  `onlyNew` window returned only 5 awards on 2026-12-04 where a wider
  window returns more. Widen `sinceDays` to 30 if your week looks empty.
