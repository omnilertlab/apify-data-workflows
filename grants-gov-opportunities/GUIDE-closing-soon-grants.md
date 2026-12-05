# Find federal grants closing soon — before the deadline passes

**The job:** you write grant proposals, or you sell to organisations
that do. A federal grant closing in the next 30 days is actionable:
there is still time to read the funding opportunity, check eligibility
and draft the application. A grant closing in eight months, or one
already closed, is noise. Grants.gov publishes every US federal grant
opportunity, but the raw feed does not rank anything by deadline — and
most of it is long-dated program statements. This guide shows how to
turn grants closing soon into one short morning alert with the
Grants.gov Federal Grant Opportunities Actor ([Apify
Store](https://apify.com/omnilertlab/grants-gov-opportunities),
`omnilertlab/grants-gov-opportunities`, $0.001 per opportunity saved —
the cheapest rate in the Store for this data).

No API key, no login, no paywall: the Actor reads the official public
Grants.gov API and returns one dataset item per opportunity, newest
first. Every item carries a `closingSoon` signal — `true` when the
close date is within 30 days — plus `daysUntilClose` so you can rank
the list by urgency.

## The exact input to use

Daily monitor — grants closing within 30 days, no repeats:

```json
{
  "agency": "",
  "closingWithinDays": 30,
  "includeDetails": true,
  "deduplicate": true,
  "keyword": "",
  "maxResults": 25,
  "onlyNew": false,
  "oppStatus": "posted"
}
```

What each piece does:

- `closingWithinDays: 30` — the single most important setting for
  this job: only opportunities whose close date falls within the next
  30 days are saved. `0` means no filter (the default input watches
  everything posted). The range is 0–365.
- `onlyNew: false` — deliberately **off** for this job. `onlyNew`
  keeps only opportunities posted in the last 7 days, and a grant
  posted three months ago that closes in ten days is exactly what this
  alert must catch. `closingWithinDays` does the filtering here, not
  the posting date.
- `oppStatus: "posted"` — open opportunities only. `"forecasted"` is
  grants not yet open, `"closed"` / `"archived"` are past. `"all"`
  returns every status.
- `deduplicate: true` — skips opportunities already returned on an
  earlier run (Key-Value Store `seen-grants-gov`, 30-day retention).
  Skipped opportunities cost nothing, so a daily run returns zero
  duplicates.
- `maxResults: 25` — also caps what one run can cost: at most 25
  result-item charges per run.
- `agency` — a 2–6 letter top-agency code to watch one agency only,
  e.g. `"HHS"`, `"NSF"`, `"DOE"`, `"DOD"`. Leave empty for all federal
  agencies. Filtering is client-side on the agency code prefix, so
  `"HHS"` matches `HHS-…` codes.
- `keyword` — free-text keyword across titles. Change it to your
  field: `"health"`, `"energy"`, `"education"`. Leave it empty to
  watch every grant closing soon.
- `includeDetails: true` — fetches each opportunity's detail record
  for the award ceiling/floor, eligibility, funding instruments, CFDA
  programs and top agency. Leave it on unless you only need titles
  and dates.
- `includeSummaryInDataset: false` (default) — the run summary lives
  in the Actor's default Key-Value Store under key `RUN_SUMMARY`, and
  the dataset holds only uniform opportunity rows. Leave it off unless
  you want the summary appended as the last dataset item.

## What each signal field means

| Field | Meaning for your application list |
|---|---|
| `closingSoon` | `true` = close date within 30 days. The alert keeps exactly these rows. `false` = further out (or no close date at all). |
| `daysUntilClose` | Whole days from the run to the close date. `4` means four days left — act today. `null` when the source gives no close date. |
| `closeDate` | The closing date as published, `YYYY-MM-DD`. Open it with `sourceUrl` — the date is the deadline, not a suggestion. |
| `awardCeilingUsd` / `awardFloorUsd` | The most and least the grant can award, when Grants.gov publishes them. `null` when unpublished; `0` when the source publishes a zero floor. Do not rank on the ceiling alone — a $129M ceiling on an invitation-only program is not the same opportunity as a $900K open one. |
| `eligibility` | Applicant types, verbatim from the detail record (e.g. nonprofits, state governments, "Others — see Additional Information on Eligibility"). Read it before drafting: some opportunities in this feed are invitation-only. |
| `fundingInstruments` | `Grant`, `Cooperative Agreement`, etc. A cooperative agreement means the agency stays involved after the award — different workload from a plain grant. |
| `cfdaNumbers` | The Assistance Listing (CFDA) program numbers, e.g. `93.224` (health-center grants), `16.076` (justice assistance). Use them to confirm the opportunity is really in your program before opening it. |
| `agency` / `agencyCode` / `topAgency` | The awarding office, its code and its top-level department (e.g. Bureau of Justice Assistance / `USDOJ-OJP-BJA` / Department of Justice). |
| `openDate` | When the opportunity opened. With `onlyNew: false` this can be months ago — that is expected; the job is about the close date, not the open date. |
| `opportunityId` / `opportunityNumber` / `sourceUrl` | The stable Grants.gov ID, the human-readable number and the Grants.gov page. Use `sourceUrl` in the alert so an applicant can open the opportunity in one click. |
| `deduplicated` | `true` when the item passed the dedup store check. |

## Worked example, end to end

Real run `eKkDelLVNuGWfYBVH`, 2026-12-05, monitor input
(`closingWithinDays: 30`, `oppStatus: "posted"`, `maxResults: 5` —
run with `deduplicate: false`; the 5 opportunities were unseen, so
`deduplicate: true` would have returned the same 5 rows). 38
opportunities examined, 5 saved, all 5 `closingSoon: true`. Total
award ceiling **$178,641,116**. The full rows are in
`sample-dataset.json` / `sample-dataset.csv` in this folder.

**The signal: five federal grants closing within 25 days, worth
$178.6M in combined ceilings — including one closing in 4 days.**

- **Bureau of Justice Assistance — closes 2026-12-09, 4 days left**
  — "BJA FY 2026 Bridging Immigration-Related Deficits Experienced
  Nationwide Program: Memphis Safe Initiative Invitation to Apply
  (Tennessee Bureau of Investigation)", ceiling **$129,858,216**,
  CFDA 16.076. The tightest deadline in the run and the largest
  ceiling — but read the title: this one is an invitation to apply,
  not an open call. The alert catches it; eligibility decides whether
  it is yours.
- **Office of Juvenile Justice Delinquency Prevention — closes
  2026-12-15, 10 days left** — "OJJDP FY 2026 Invited to Apply -
  Regional Children's Advocacy Centers Program", ceiling **$900,000**,
  CFDA 16.758, Cooperative Agreement. Ten days to apply, and again an
  invited program — the pattern in this week's closing-soon feed is
  that the fastest-closing grants are often invitation-only, so the
  eligibility field is the second thing to read after the date.
- **Health Resources and Services Administration — closes
  2026-12-30, 25 days left** — three separate "Fiscal Year (FY) 2027
  Service Area Competition (SAC)" opportunities, ceilings
  **$19,182,000**, **$22,024,900** and **$6,676,000**, all CFDA
  93.224, all plain Grants. Same program name, three different
  opportunity IDs and service areas — the alert lists each one
  separately, and each needs its own application. Twenty-five days is
  a workable window for a health-center applicant watching HRSA.

Two honest reads that matter: **three of the five rows share one
program name** — that is not duplication, it is how Grants.gov
publishes area-specific competitions, and `deduplicate` correctly
keeps all three because their opportunity IDs differ. And **the two
fastest-closing grants are both invitation-only** — a closing-soon
feed is a triage list, not a shortlist; the ceiling is the prize, the
eligibility field is the gate.

## Automate it: the alert workflow

Import `n8n-workflow-alert.json` into n8n. It runs daily at 08:30,
calls the Actor with the monitor input above (`closingWithinDays: 30`,
`deduplicate`, `maxResults: 25`), keeps only `closingSoon === true`
rows, and posts one Slack message per morning with the matches. Zero
matches posts nothing.

Before activating: set the `APIFY_TOKEN` environment variable (or an
n8n HTTP Header Auth credential) and replace the placeholder Slack
webhook URL (`https://hooks.slack.com/services/YOUR/WEBHOOK/URL`) with
your own incoming webhook. Never commit a token or webhook URL.

Against the real 2026-12-05 run above, the filter keeps 5 of the 5
rows — verified by running the filter code against
`sample-dataset.json` in Node. A run with only `closingSoon: false`
rows posts nothing.

Prefer the summary over the rows? Fetch the `RUN_SUMMARY` record from
the run's default Key-Value Store (`GET /v2/key-value-stores/{storeId}/
records/RUN_SUMMARY`) for `itemsSaved`, `countsByAgency`,
`countsByOppStatus`, `totalAwardCeilingUsd` and `newestCloseDate` — no
need to loop over the opportunities. On this run it reads
`itemsSaved: 5`, `countsByAgency: { "Health Resources and Services
Administration": 3, "Bureau of Justice Assistance": 1, "Office of
Juvenile Justice Delinquency Prevention": 1 }`,
`countsByOppStatus: { posted: 5 }`, `totalAwardCeilingUsd: 178641116`,
`newestCloseDate: "2026-12-30"`.

## What it costs

Pay-Per-Event: $0.00005 per run start + **$0.001 per opportunity
saved** — the cheapest rate in the Store for this data. The daily
monitor above costs at most 25 × $0.001 + $0.00005 ≈ **$0.025/day**,
about **$0.76/month if every single day returned 25 new grants
closing soon**. In practice it costs far less: `deduplicate` skips
repeats (free), most days have only a handful of grants closing
within 30 days, and `'closingSoon: false'` rows still cost $0.001 each
even though the alert drops them — the signal is computed from the
run's rows, so the run has to save them first. Empty runs and errors
are never charged.

## Limits, stated plainly

- The first run after install is a baseline: every grant closing
  within 30 days is new and `deduplicate` has nothing to compare
  against. The zero-duplicate feed starts from the second daily run.
- `deduplicate` keeps seen opportunity IDs for 30 days only; an
  opportunity first seen more than 30 days ago can be returned again
  if it still matches.
- `closingWithinDays` is a client-side filter on the published close
  date: the Actor scans the newest-posted opportunities first (open
  date descending), so a grant that opened long ago but closes soon
  still appears — it just takes more pages to reach. This run examined
  38 opportunities to find 5 closing within 30 days.
- Titles come verbatim from Grants.gov and can contain HTML entities
  — the OJJDP title in this sample carries `&rsquo;` in the raw data.
  That is the source's spelling, not a bug in the Actor.
- A grant closing in 4 days is often already too late to draft a
  competitive application from scratch — the workflow alerts on the
  full 30-day window so you see it while there is still time to act,
  and the fastest closers are frequently invitation-only, so check
  `eligibility` before spending effort.
- Grants.gov data lags the real publication by hours, and the 30-day
  window returned only 5 grants on 2026-12-05. Widen
  `closingWithinDays` toward 90, drop the `keyword`, or set an
  `agency` code if your morning looks empty.
