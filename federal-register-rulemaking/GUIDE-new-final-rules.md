# Never miss a new final rule

**The job:** you track US federal regulation — as a compliance
officer, a government-affairs lead, a lawyer, or a seller whose
customers live under a regulator's rules. The document that matters
is a **final rule**: the agency's finished regulation, published in
the Federal Register, with an effective date. A proposed rule is a
comment window; a notice is an announcement; a final rule is law in
effect. Final rules land in batches, most mornings bring a handful,
and the one that changes your obligations is buried between technical
amendments and routine updates. This guide shows how to turn new
final rules into one short morning alert with the Federal Register
Rules & Notices Monitor Actor ([Apify
Store](https://apify.com/omnilertlab/federal-register-rulemaking),
`omnilertlab/federal-register-rulemaking`, $0.002 per document
saved).

No API key, no login, no paywall: the Actor reads the official
public federalregister.gov API and returns one dataset item per
document, newest first. Every item carries the document number,
title, type, publication date, agencies, abstract, and links to the
full text on federalregister.gov and govinfo.gov (see below).

## The exact input to use

Daily monitor — new final rules from every agency, no repeats:

```json
{
  "agency": "",
  "deduplicate": true,
  "documentType": "RULE",
  "includeSummaryInDataset": false,
  "maxResults": 5,
  "searchTerm": ""
}
```

What each piece does:

- `documentType: "RULE"` — the single most important setting for
  this job: only final rules are saved. The API's type codes are
  `RULE` (final rule), `PRORULE` (proposed rule), `NOTICE`,
  `PRESDOCU` (presidential document), `SUNSHINE`, and `CORRECT`
  (correction). Use `any` for all types. Note the code is
  `PRORULE`, not `PROPOSED_RULE` — the display name is rejected
  by the API and by this Actor's input validation, so never use it.
  Proposed rules are where the comment window is: if you also want
  them, set `documentType: "any"` and change the alert filter below
  to keep `Rule` or `Proposed Rule` rows (one run cannot fetch two
  types separately — `any` is the way).
- `agency: ""` — all agencies. Set one agency slug to watch a
  single regulator, e.g. `"environmental-protection-agency"`,
  `"securities-and-exchange-commission"`, or
  `"food-and-drug-administration"`. One slug per run — to watch
  three agencies, run the workflow three times with a different
  slug, or leave it empty and let the alert filter by agency name
  in the dataset.
- `searchTerm: ""` — deliberately empty. The daily monitor wants
  whatever is newest across the whole Register, not one topic. Set
  it to watch one subject instead, e.g. `"artificial
  intelligence"` — the sample the Actor shipped with on Dec 2 used
  exactly that term, and 1 of its 5 documents was a final rule.
- `deduplicate: true` — skips documents already returned on an
  earlier run (Key-Value Store `seen-federal-register`, 30-day
  retention). Skipped documents cost nothing, so a daily run returns
  only genuinely new final rules. The first run after install is a
  baseline: the five newest final rules are all new, and the
  zero-duplicate feed starts from the second daily run.
- `maxResults: 5` — the maximum documents saved per run, and the
  cost cap: at most 5 result-item charges per run. In practice a
  day brings a handful of new final rules at most, and
  `deduplicate` means most mornings return zero.
- `includeSummaryInDataset: false` (default) — the run summary
  lives in the Actor's default Key-Value Store under key
  `RUN_SUMMARY`, and the dataset holds only uniform document rows.
  Leave it off unless you want the summary appended as the last
  dataset item.

## What each signal field means

| Field | Meaning for your watchlist |
|---|---|
| `type` | The signal. `Rule` = a final rule — the only rows the alert keeps. `Proposed Rule` = a proposed rule with a comment window (see the `documentType` note above if you want these too). `Notice` = announcements, requests for comment, meetings, information collections. `Presidential Document` = executive orders and proclamations. `Sunshine Act Meeting` and `Correction` are rare. The run summary counts all types on every run (`countsByType` always carries the types present). |
| `documentNumber` | The stable Federal Register ID (`2026-24804` = year + sequence). `deduplicate` keys on it, so the same document is never returned twice. |
| `publicationDate` | When the document was published in the Register, `YYYY-MM-DD`. The Register publishes on business days, and the API already lists the next issue — so a Saturday run can return documents dated the following Monday (see the worked example). The monitor catches publication, not the effective date: the effective date lives inside the document itself. |
| `agencies` | Who published it, by name — multiple agencies joined with `; `. Two of the five rows below are Homeland Security, but from different components (CBP vs the Department itself) — count agencies, not rows, when you size a morning. |
| `title` | The document's title, in the Register's words. It says what the rule does; the abstract says why. |
| `abstract` | The Register's summary of the rule — the substance of the alert. Read it with the title: a technical amendment and a catch-limit revision look alike as titles and nothing alike as consequences. |
| `htmlUrl` / `pdfUrl` | The full document on federalregister.gov and the official PDF on govinfo.gov. The Actor returns document metadata, not the full text — open `htmlUrl` to read what the rule actually says and when it takes effect. |
| `deduplicated` | `true` when the item passed the dedup store check. |

## Worked example, end to end

Real run `1JsBcuqXwgCWrD05F`, 2026-12-05, monitor input with
`deduplicate: false` (the guide's monitor input uses `deduplicate:
true`, which returns the same five rows on a fresh watchlist and then
only new final rules from the second daily run). 5 documents
examined, 5 saved, all 5 `Rule`. The full rows are in
`sample-dataset.json` / `sample-dataset.csv` in this folder.

**The signal: five new final rules — two of them from Homeland
Security, and all five from a single Monday issue.**

- **2026-24804 — Homeland Security Department; U.S. Customs and
  Border Protection** — "Technical Amendment to List of User Fee
  Airports: Adding Waterbury-Oxford Airport and Removing Two
  Airports". CBP designates Waterbury-Oxford Airport in Oxford,
  Connecticut as a user fee airport, and ends user fee status for
  Greater Binghamton Airport and Ithaca Tompkins Regional Airport.
  A technical amendment — the rule changes a list, not a policy —
  and the row to skim past first.
- **2026-24792 — Library of Congress; Copyright Royalty Board** —
  "Cost of Living Adjustment to Royalty Rates for Webcaster
  Statutory License". The Copyright Royalty Judges announce COLAs
  in the royalty rates commercial and noncommercial noninteractive
  webcasters pay for eligible transmissions. If you run a webcasting
  service, this is the row that changes what you pay.
- **2026-24772 — Commerce Department; National Oceanic and
  Atmospheric Administration** — "Coastal Migratory Pelagic
  Resources in the Gulf of America and Atlantic Region; Framework
  Amendment 14". NMFS revises the stock annual catch limit for
  Gulf Spanish mackerel from the latest stock assessment, and swaps
  the accountability measure from an in-season closure to a
  post-season one. The sharpest row in the sample — a catch limit
  and an enforcement mechanism, both changed in one rule.
- **2026-24768 — Homeland Security Department** — "Update to
  Notification of Travel Authorization Validity Period Changes
  Under the Visa Waiver Program". DHS moves notice of ESTA validity
  period changes off the Federal Register and onto the DHS Visa
  Waiver Program website. A rule about not publishing in the
  Register, published in the Register — and the one that matters if
  you advise travellers, because the notice channel itself moved.
- **2026-24738 — Treasury Department; Alcohol and Tobacco Tax and
  Trade Bureau** — "Establishment of the Conneaut Creek
  Viticultural Area". TTB establishes the ~37,116-acre Conneaut
  Creek AVA in Ashtabula County, Ohio, inside the Lake Erie
  viticultural area — vintners there can now label origin as
  Conneaut Creek. The smallest-consequence row in the run, and a
  reminder that final rules range from a wine label to a catch
  limit.

Two honest reads that matter. **First, all five rows share one
publication date, 2026-12-07 — a Monday.** The Register publishes
in daily issues, so a morning's batch is one issue's final rules,
and the API lists the next issue before the weekend is over: this
run executed on Saturday Dec 5 and returned Monday's issue. That is
the feed working as designed, not a date error — but it means the
alert can arrive two days before the issue date, and the effective
date is still inside the document, not in the metadata. **Second,
the filter kept 5 of 5 rows, because the input already restricts
to `RULE`.** The filter is the gate if you later widen
`documentType` to `any`: then a morning's batch is mostly notices,
and the filter is what keeps the alert to final rules only.

## Automate it: the alert workflow

Import `n8n-workflow-alert.json` into n8n. It runs daily at 08:30,
calls the Actor with the monitor input above (`documentType:
"RULE"`, `deduplicate`, `maxResults: 5`, all agencies, no search
term), keeps only `type === "Rule"` rows, and posts one Slack
message per morning with the matches. Zero matches posts nothing.

Before activating: set the `APIFY_TOKEN` environment variable (or an
n8n HTTP Header Auth credential) and replace the placeholder Slack
webhook URL (`https://hooks.slack.com/services/YOUR/WEBHOOK/URL`) with
your own incoming webhook. Never commit a token or webhook URL.

Against the real 2026-12-05 run above, the filter keeps 5 of the 5
rows — verified by running the filter code against
`sample-dataset.json` in Node. A run with no `Rule` rows (for
example a run widened to `documentType: "any"` on a notices-only
morning) posts nothing, and an empty input posts nothing.

Prefer the summary over the rows? Fetch the `RUN_SUMMARY` record
from the run's default Key-Value Store (`GET /v2/key-value-stores/{storeId}/
records/RUN_SUMMARY`) for `itemsSaved`, `countsByType`,
`topAgencies` and `newestPublicationDate` — no need to loop over
the documents. On this run it reads `itemsSaved: 5`,
`countsByType: { "Rule": 5 }`,
`topAgencies: [{ "name": "Homeland Security Department",
"count": 2 }, { "name": "Alcohol and Tobacco Tax and Trade
Bureau", "count": 1 }, { "name": "Commerce Department",
"count": 1 }, { "name": "Copyright Royalty Board", "count": 1 },
{ "name": "Library of Congress", "count": 1 }]`,
`newestPublicationDate: "2026-12-07"`, `hitsExamined: 5`.

## What it costs

Pay-Per-Event: $0.00005 per run start + **$0.002 per document
saved**. The daily monitor above costs at most 5 × $0.002 +
$0.00005 ≈ **$0.01/day**, about **$0.31/month if every single day
returned 5 new final rules** — which never happens, because
`deduplicate` skips repeats (free) and most mornings bring fewer
than five new rules. In practice the daily monitor costs
**$0.00–0.01/day**: the sample run saved 5 documents for about
$0.01, and a quiet morning with zero new rules costs only the
$0.00005 run start. Empty runs and errors are never charged.

One honest cost note: the monitor pays for every new final rule
saved, not just the ones you act on — the filter runs after the
save. If you only care about one agency, set `agency` to its slug
instead: the Actor then fetches that agency's rules only, and the
alert filter stays on as a safety net. The trade-off is losing the
rest of the Register from your dataset — you can no longer see
which other agencies published that morning.

## Limits, stated plainly

- The first run after install is a baseline: the five newest final
  rules are all new and `deduplicate` has nothing to compare
  against. The zero-duplicate feed starts from the second daily run.
- `deduplicate` keeps seen document numbers for 30 days only; a
  document first seen more than 30 days ago can be returned again
  if it still matches — in practice the daily scan ends long before
  that matters.
- The Actor returns document metadata, not the full text. The
  abstract tells you what the rule does, but the substance — the
  effective date, the exact regulatory text, the comment history —
  is in the document itself: open `htmlUrl` (linked in every alert
  line) to read it.
- A final rule's publication date is not its effective date. Most
  rules take effect 30 days after publication; some are immediate,
  some are delayed. The monitor catches publication — check the
  document for the effective date before you act.
- The Register publishes on business days only, and the API lists
  the next issue early — a Saturday run can return Monday-dated
  documents. A quiet weekend means no new issue, not a broken
  workflow — check `RUN_SUMMARY` if you want proof the run
  happened: `itemsSaved: 0` with `chargeLimitReached: false` is a
  healthy quiet run.
- One agency slug per run. Watching three agencies means three
  daily runs (one per slug) — or one run with `agency` empty and
  the filter narrowed by agency name in the dataset.
