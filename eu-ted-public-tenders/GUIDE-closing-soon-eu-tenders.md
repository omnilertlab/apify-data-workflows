# Find EU tenders closing soon — before the deadline passes

**The job:** you bid on EU public contracts, or you sell to companies
that do. A call for tender closing in the next 30 days is actionable:
there is still time to read the documents, price the work and submit.
A tender that already closed, or one with no deadline at all, is noise.
Tenders Electronic Daily (TED) publishes every EU public procurement
notice, but the raw feed does not rank anything by deadline — and most
notices in it are award notices for contracts already signed. This guide
shows how to turn new EU calls for tender into one short morning alert
with the EU Public Tenders & Contract Awards Monitor Actor ([Apify
Store](https://apify.com/omnilertlab/eu-ted-public-tenders),
`omnilertlab/eu-ted-public-tenders`, $0.002 per notice saved).

No API key, no login, no paywall: the Actor reads the official public
TED search API and returns one dataset item per notice, newest first.
Every item carries a `deadlineUrgency` signal — `'urgent'` when the
submission deadline is within 7 days, `'soon'` within 30 days,
`'standard'` when it is further out, `'closed'` when the deadline has
passed, `'unknown'` when the source gives no deadline at all.

## The exact input to use

Daily monitor — new calls for tender only, no repeats:

```json
{
  "searchTerm": "software",
  "noticeType": "competition",
  "onlyNew": true,
  "sinceDays": 7,
  "deduplicate": true,
  "maxResults": 25,
  "buyerCountry": "",
  "cpvCode": "",
  "includeSummaryInDataset": false
}
```

What each piece does:

- `searchTerm: "software"` — free-text keyword across notice titles and
  text. Change it to your market: `"construction"`, `"medical devices"`,
  `"consulting"`. Leave it empty to watch every new call for tender.
- `noticeType: "competition"` — calls for tender only. This is the
  single most important setting for this job: `"any"` also returns
  contract-award notices (`can-standard`), which are contracts already
  signed and almost never carry a deadline — they flood the feed with
  `'unknown'` urgency. `"result"` is award notices only.
- `onlyNew: true` + `sinceDays: 7` — monitor mode: only notices
  published in the last 7 days. This is what makes the alert "this
  week" instead of "the whole TED archive".
- `deduplicate: true` — skips notices already returned on an earlier
  run (Key-Value Store `seen-eu-ted`, 30-day retention). Skipped notices
  cost nothing, so a daily run returns zero duplicates.
- `maxResults: 25` — also caps what one run can cost: at most 25
  result-item charges per run.
- `buyerCountry` — ISO alpha-3 code to watch one country only, e.g.
  `"DEU"`, `"FRA"`, `"ESP"`. Leave empty for all EU buyer countries.
- `cpvCode` — CPV classification code for the sector, e.g. `"72000000"`
  (IT services) or `"72*"` for a prefix match on all IT codes. Leave
  empty for all sectors. Combine with `searchTerm` to narrow a busy
  market.
- `includeSummaryInDataset: false` (default) — the run summary lives in
  the Actor's default Key-Value Store under key `RUN_SUMMARY`, and the
  dataset holds only uniform notice rows. Leave it off unless you want
  the summary appended as the last dataset item.

## What each signal field means

| Field | Meaning for your bid list |
|---|---|
| `deadlineUrgency` | `'urgent'` = deadline within 7 days. `'soon'` = within 30 days. `'standard'` = further out. `'closed'` = deadline passed. `'unknown'` = the source gives no deadline. The alert keeps `'urgent'` **or** `'soon'`: a 7-day window alone is usually too late to prepare a bid, and on most weeks nothing is `'urgent'` at all. |
| `deadline` | The submission deadline as published, `YYYY-MM-DD`. Empty when the source gives none — that is exactly when `deadlineUrgency` is `'unknown'`. |
| `title` | The notice title, starting with the buyer country and the CPV family (e.g. "Germany – Software package and information systems – …"). Read it first; it is the fastest triage signal in the feed. |
| `buyerName` / `buyerNameNormalized` | Who is buying, verbatim and normalized (lowercased, punctuation/suffix-stripped: `"IT-Dienstleistungszentrum Berlin (AöR)"` → `"it dienstleistungszentrum berlin a r"`), so the same buyer matches across runs even when the source spells it differently. |
| `buyerCountry` | ISO alpha-3 buyer country (`DEU`, `FRA`, `NOR`, …). Note Norway appears here: TED covers EEA buyers, not only EU members. |
| `noticeType` | `cn-standard` on competition notices (calls for tender). Award notices are `can-standard` — if you see those, your input is not on `"competition"`. |
| `publicationDate` | When TED published the notice. With `onlyNew` + `sinceDays: 7` this is always within the last week. |
| `estimatedValue` | The estimated contract value when TED publishes one. **Often null** on competition notices — TED frequently omits the value at call-for-tender stage, so do not filter or rank on it. The run summary's `totalEstimatedValue` is 0 for the same reason. |
| `cpvCodes` | The CPV classification codes for the notice (e.g. `48000000` software packages, `72200000` software programming). Use them to confirm the notice is really in your sector before opening it. |
| `noticeId` / `sourceUrl` / `documentUrl` | The stable notice ID and the TED pages for it. Use `sourceUrl` in the alert so a bidder can open the notice in one click; `documentUrl` is the raw XML. |
| `deduplicated` | `true` when the item passed the dedup store check. |

## Worked example, end to end

Real run `hBDMD9Nt4grG4heQ8`, 2026-12-04, monitor input
(`searchTerm: "software"`, `noticeType: "competition"`, `onlyNew`,
`sinceDays: 7`, `maxResults: 5` — run with `deduplicate: false`; the 5
notices were unseen, so `deduplicate: true` would have returned the same
5 rows). Window 2026-11-27 to 2026-12-04. All 5 published 2026-12-04.
Urgency: `'soon'` 2, `'standard'` 2, `'unknown'` 1, `'urgent'` 0. The
full rows are in `sample-dataset.json` / `sample-dataset.csv` in this
folder.

**The signal: two software tenders closing within 17 days, out of five
new calls this week.**

- **IT-Dienstleistungszentrum Berlin (Germany) — deadline 2026-12-21,
  `soon`** — "ITDZ Berlin: OV RV Datenschleuse", software packages
  (CPV 48000000). Seventeen days from the run to submit: a real,
  workable window for a software supplier watching the German public
  sector.
- **Haridus- ja Noorteamet (Estonia) — deadline 2026-12-14, `soon`** —
  "Tervikliku e-kursuse loomise tarkvara litsentsid ja kasutajatugi"
  (software licences and user support for building a complete e-course),
  CPV 72200000. Ten days to submit — the tightest deadline in the
  week, and the one the alert exists to catch.
- **Innlandet fylkeskommune (Norway) — deadline 2027-01-15,
  `standard`** — network equipment with licences (CPV 32400000). Worth
  knowing about, not worth a morning alert: six weeks to prepare.
- **France Travail – DG (France) — deadline 2027-01-13, `standard`** —
  design and operation of digital questionnaires on professional
  soft skills (CPV 72268000). Same read: on the radar, not urgent.
- **Verbandsgemeinde Gau-Algesheim (Germany) — no deadline,
  `unknown`** — engineering services for a fire-station build (CPV
  71300000). It matched `"software"` only loosely; with no deadline
  there is nothing to act on, and the alert drops it.

Two honest reads that matter: **no `'urgent'` row appeared this week** —
that is normal, and it is why the workflow filters `'urgent'` **or**
`'soon'`. An urgent-only filter posts nothing on most mornings and, when
it does fire, the 7-day window is usually too short to prepare a
competitive bid. And **`estimatedValue` is null on all 5 rows** — TED
omits the value at call-for-tender stage more often than not, so a
tender with no published value is not a small tender; open the notice
before judging its size.

## Automate it: the alert workflow

Import `n8n-workflow-alert.json` into n8n. It runs daily at 08:30, calls
the Actor with the monitor input above (`competition`, `onlyNew`,
`deduplicate`, `maxResults: 25`), keeps only
`deadlineUrgency === "urgent"` **or** `"soon"` rows, and posts one Slack
message per morning with the matches. Zero matches posts nothing.

Before activating: set the `APIFY_TOKEN` environment variable (or an n8n
HTTP Header Auth credential) and replace the placeholder Slack webhook URL
(`https://hooks.slack.com/services/YOUR/WEBHOOK/URL`) with your own
incoming webhook. Never commit a token or webhook URL.

Against the real 2026-12-04 run above, the filter keeps 2 of the 5 rows
(the two `'soon'` tenders) — verified by running the filter code against
`sample-dataset.json` in Node. A run with only `'standard'` / `'unknown'`
rows posts nothing.

Prefer the summary over the rows? Fetch the `RUN_SUMMARY` record from the
run's default Key-Value Store (`GET /v2/key-value-stores/{storeId}/records/
RUN_SUMMARY`) for `itemsSaved`, `countsByDeadlineUrgency`,
`countsByNoticeType`, `topBuyers` and `totalEstimatedValue` — no need to
loop over the notices. On this run it reads `itemsSaved: 5`,
`countsByDeadlineUrgency: { urgent: 0, soon: 2, standard: 2, closed: 0,
unknown: 1 }`, `countsByNoticeType: { cn-standard: 5 }`,
`totalEstimatedValue: 0`.

## What it costs

Pay-Per-Event: $0.00005 per run start + **$0.002 per notice saved**. The
daily monitor above costs at most 25 × $0.002 + $0.00005 ≈ **$0.05/day**,
about **$1.50/month if every single day returned 25 new tenders**. In
practice it costs far less: `deduplicate` skips repeats (free), most days
have only a handful of new calls for tender in one keyword, and
`'standard'` / `'unknown'` rows still cost $0.002 each even though the
alert drops them — the signal is computed from the run's rows, so the run
has to save them first. Empty runs and errors are never charged.

## Limits, stated plainly

- `'unknown'` urgency means the source published no deadline — common
  on award notices and some competition notices. It is not a bug in the
  Actor. If your week is full of `'unknown'` rows, check that
  `noticeType` is `"competition"`: award notices almost never carry a
  deadline.
- `estimatedValue` is null on most competition notices in the source;
  `totalEstimatedValue` in the run summary is 0 for the same reason. Do
  not rank or filter on value — open the notice.
- The first run after install is a baseline: every notice is new and
  `deduplicate` has nothing to compare against. The zero-duplicate feed
  starts from the second daily run.
- `deduplicate` keeps seen notice IDs for 30 days only; a notice first
  seen more than 30 days ago can be returned again if it still matches.
- TED data lags the real publication by hours, and the 7-day `onlyNew`
  window returned only 5 software calls for tender on 2026-12-04.
  Widen `sinceDays` to 30, drop `searchTerm`, or add a `cpvCode`
  prefix (e.g. `"72*"`) if your week looks empty.
- A deadline inside 7 days (`'urgent'`) is often already too late to
  bid competitively — the workflow deliberately alerts on `'soon'` too,
  so you see a tender while there is still time to act.
