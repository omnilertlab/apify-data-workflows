# Never miss a Class I FDA recall

**The job:** you sell, distribute, prescribe, or buy drugs — or you
advise companies that do. The FDA recall that matters is a **Class I**:
the agency's most serious classification, for a product where there is
a reasonable probability of serious adverse health consequences or
death. Class I recalls are rare, and they are the ones that trigger
customer notifications, pharmacy holds, distributor quarantines, and
press coverage. Everything else the FDA publishes most days is
Class II — real recalls, but routine quality deviations that rarely
change what you do before lunch. This guide shows how to turn new
Class I drug recalls into one short morning alert with the FDA
Enforcement Recalls Actor ([Apify
Store](https://apify.com/omnilertlab/openfda-enforcement-recalls),
`omnilertlab/openfda-enforcement-recalls`, $0.002 per recall saved).

No API key, no login, no paywall: the Actor reads the official public
openFDA enforcement API and returns one dataset item per recall,
newest first. Every item carries the classification, the recalling
firm, the product and lot, the reason for the recall, and the
distribution pattern — plus the three dates that tell you how fresh
the news is (see below).

## The exact input to use

Daily monitor — new drug recalls, no repeats, Class I filtered by the
alert:

```json
{
  "category": "drug",
  "classification": "",
  "deduplicate": true,
  "endDate": "",
  "maxResults": 5,
  "search": "",
  "startDate": "",
  "status": ""
}
```

What each piece does:

- `category: "drug"` — the enforcement category: `drug`, `food`, or
  `device`. One category per run; the Actor takes a single value, so
  run the workflow once per category if you watch more than one.
  This guide watches drugs, where a Class I recall is a patient-safety
  event.
- `classification: ""` — deliberately left empty. The Actor fetches
  every new drug recall and the alert filter below keeps only
  Class I rows. Leaving it empty keeps the full picture in your
  dataset (you can see the Class II volume the filter skipped), and
  the filter is the gate if you later narrow the input.
- `deduplicate: true` — skips recalls already returned on an earlier
  run (Key-Value Store `seen-openfda`, 30-day retention). Skipped
  recalls cost nothing, so a daily run returns only genuinely new
  recalls. The first run after install is a baseline: the five newest
  drug recalls are all new, and the zero-duplicate feed starts from
  the second daily run.
- `maxResults: 5` — the maximum recalls saved per run, and the cost
  cap: at most 5 result-item charges per run. In practice a day
  brings a handful of new drug recalls at most, and `deduplicate`
  means most mornings return zero.
- `startDate` / `endDate` — a report-date window in `YYYY-MM-DD`,
  e.g. `"startDate": "2026-01-01"`. Leave both empty for this job:
  the daily monitor wants whatever is newest, and `deduplicate`
  already guarantees you only see each recall once.
- `search` — free-text search across firm, product, and reason, e.g.
  `"aspirin"`, or openFDA field syntax such as
  `recalling_firm:"Pfizer"`. Leave empty to watch the whole drug
  feed; set it to watch one firm or product family.
- `status` — filter by recall status (`Ongoing`, `Completed`,
  `Terminated`, `Pending`). Leave empty: a Class I that just closed
  is still worth knowing about on the morning it lands.
- `includeSummaryInDataset: false` (default) — the run summary lives
  in the Actor's default Key-Value Store under key `RUN_SUMMARY`, and
  the dataset holds only uniform recall rows. Leave it off unless you
  want the summary appended as the last dataset item.

## What each signal field means

| Field | Meaning for your watchlist |
|---|---|
| `classification` | The signal. `Class I` = reasonable probability of serious adverse health consequences or death — the only rows the alert keeps. `Class II` = the product may cause temporary or reversible harm — the routine bulk of the feed. `Class III` = not likely to cause harm. The run summary counts all three on every run (`countsByClassification` always carries all three keys). |
| `reasonForRecall` | Why the product was pulled, in the FDA's words — the substance of the alert. `CGMP Deviations`, `Product Mix-up`, `Presence of Foreign Substance`, `Failed Dissolution Specifications` are the common Class II reasons; a Class I reason usually names the hazard outright (see the worked Class I example below). |
| `recallNumber` | The stable FDA recall ID (`D-0184-2027` = drug, fiscal year 2027). `deduplicate` keys on `category` + recall number, so the same recall is never returned twice. |
| `eventId` | Groups lots of the same recall event. Two rows can share one `eventId` — the Sun Pharma rows below are two lots of the same failed-dissolution event, not two recalls. Count events, not rows, when you size an incident. |
| `recallingFirm` | Who initiated the recall. Spelling comes verbatim from the FDA, so the same firm can appear in different cases (`SUN PHARMACEUTICAL INDUSTRIES INC` vs `Teva Pharmaceuticals USA, Inc`) — that is the source's spelling, not a bug in the Actor. |
| `productDescription` | Product, strength, pack, and NDC where the FDA gives one. Read it with `codeInfo` (lot + expiry): a recall is a lot, not a product — the same drug from another lot is unaffected. |
| `recallInitiationDate` / `reportDate` / `centerClassificationDate` | Three dates, all `YYYYMMDD` (not `YYYY-MM-DD`). Initiation is when the firm started the recall; report is when the FDA published it; center classification is when the FDA assigned the class. The gap between initiation and report is the news lag — usually days to weeks. |
| `status` | `Ongoing` on most fresh rows — the recall is still being executed. `Completed` / `Terminated` arrive later and are still worth seeing once, which is why the monitor does not filter on status. |
| `distributionPattern` | Where the recalled lot went: `Nationwide in the USA`, `U.S. Nationwide`, or a state list (`NY only`). This is your exposure check — a nationwide Class I is a different morning from a single-state one. |
| `city` / `state` / `country` | The recalling firm's location, not the distribution area — do not confuse the two. |
| `deduplicated` | `true` when the item passed the dedup store check. |

## Worked example, end to end

Real run `goFGf32K8gfTYeskQ`, 2026-12-05, default input with
`deduplicate: false` (the guide's monitor input uses `deduplicate:
true`, which returns the same five rows on a fresh watchlist and then
only new recalls from the second daily run). 6 recalls examined, 5
saved, all 5 `Class II`. The full rows are in
`sample-dataset.json` / `sample-dataset.csv` in this folder.

**The signal: five new drug recalls — and zero of them are Class I,
so this morning the alert posts nothing. That is the design, not a
failure.**

- **D-0184-2027 — Advanced Cosmetic Research Laboratories, Inc.**
  — Shield Labs body acne wash (benzoyl peroxide 10%), lot 0728P7,
  exp. 07/2027. Reason: `CGMP Deviations`. Distribution: NY only.
  Report date 20261125. A manufacturing-practice deviation on a
  cosmetic-drug wash, confined to one state — Class II, correctly
  skipped by the alert.
- **D-0193-2027 — Teva Pharmaceuticals USA, Inc.** — Dasatinib
  Tablets 100 mg, lot 6267124. Reason: `Product Mix-up: 50mg
  Dasatinib tablets found in two bottles of Dasatinib 100mg
  tablets`. Distribution: nationwide. Report date 20261125. The
  sharpest row in the sample — a wrong-strength oncology drug in the
  bottle — and still Class II, because the mix-up was caught in two
  bottles. Worth reading, not worth a 08:30 alarm.
- **D-0183-2027 — Unichem Pharmaceuticals USA Inc.** — Amiodarone
  Hydrochloride Tablets 200 mg, lot ZMRH25054. Reason: `Presence of
  Foreign Substance`. Distribution: U.S. nationwide. Report date
  20261125. A cardiac drug with a foreign substance — the kind of row
  that looks alarming until the classification says Class II.
- **D-0187-2027 + D-0186-2027 — SUN PHARMACEUTICAL INDUSTRIES INC**
  — Sumatriptan and Naproxen Sodium Tablets 85 mg/500 mg, lots
  DNG0559A and DNG0559B (different NDCs, same event `100207`).
  Reason on both: `Failed Dissolution Specifications: (OOS) results
  was observed for dissolution Test during the analysis performed at
  the 12month Stability`. Distribution: nationwide. Report date
  20261125. Two rows, one event — count it once.

Two honest reads that matter. **First, the feed had not moved since
the previous sample (2026-12-02): the newest report date is still
20261125.** The FDA drug-enforcement feed publishes in batches, and
no new drug recalls were reported between Dec 2 and Dec 5 — the
sample re-fetched from this run is the same five rows, not a stale
copy. A quiet feed is normal; the monitor's value is the morning a
Class I does land. **Second, the filter kept 0 of 5 rows, and that is
exactly what you want it to do.** If the filter kept Class II rows,
the alert would fire on CGMP deviations and failed-dissolution lots
most mornings, and the one morning a Class I lands you would have
stopped reading it.

What a Class I alert actually looks like: the most recent Class I
drug recall in the public feed is **D-0189-2027 — IBeautiStore.com**,
UMARY Acido Hialuronico (hyaluronic acid 850 mg capsules), report
date 20261118 — marketed without an approved NDA/ANDA, and FDA
laboratory analysis found the product tainted with undeclared
Dexamethasone and Diclofenac. That is the Class I pattern: an
undeclared active ingredient in a product sold as a supplement, with
a named hazard. (This row was fetched directly from the public
openFDA API as a filter-test fixture — it is not part of the sample
dataset, which holds only the five rows from the Actor run above.
The filter test keeps exactly this row and none of the five Class II
rows; see "Automate it" below.)

## Automate it: the alert workflow

Import `n8n-workflow-alert.json` into n8n. It runs daily at 08:30,
calls the Actor with the monitor input above (`category: "drug"`,
`deduplicate`, `maxResults: 5`), keeps only
`classification === "Class I"` rows, and posts one Slack message per
morning with the matches. Zero matches posts nothing.

Before activating: set the `APIFY_TOKEN` environment variable (or an
n8n HTTP Header Auth credential) and replace the placeholder Slack
webhook URL (`https://hooks.slack.com/services/YOUR/WEBHOOK/URL`) with
your own incoming webhook. Never commit a token or webhook URL.

Against the real 2026-12-05 run above, the filter keeps 0 of the 5
rows — verified by running the filter code against
`sample-dataset.json` in Node, so the workflow posts nothing that
morning. Against a mixed input (the same 5 rows plus the real Class I
fixture D-0189-2027 above), the filter keeps exactly the Class I row
and posts one alert line for it; an empty input posts nothing.

Prefer the summary over the rows? Fetch the `RUN_SUMMARY` record from
the run's default Key-Value Store (`GET /v2/key-value-stores/{storeId}/
records/RUN_SUMMARY`) for `itemsSaved`, `countsByClassification`,
`topRecallingFirms` and `newestReportDate` — no need to loop over the
recalls. On this run it reads `itemsSaved: 5`,
`countsByClassification: { "Class I": 0, "Class II": 5,
"Class III": 0 }`,
`topRecallingFirms: [{ "name": "SUN PHARMACEUTICAL INDUSTRIES INC",
"count": 2 }, { "name": "Advanced Cosmetic Research Laboratories,
Inc.", "count": 1 }, { "name": "Teva Pharmaceuticals USA, Inc",
"count": 1 }, { "name": "Unichem Pharmaceuticals USA Inc.",
"count": 1 }]`, `newestReportDate: "20261125"`,
`hitsExamined: 6`.

## What it costs

Pay-Per-Event: $0.00005 per run start + **$0.002 per recall saved**.
The daily monitor above costs at most 5 × $0.002 + $0.00005 ≈
**$0.01/day**, about **$0.31/month if every single day returned 5 new
drug recalls** — which never happens, because the feed publishes in
batches and `deduplicate` skips repeats (free). In practice the daily
monitor costs **$0.00–0.01/day**: the sample run saved 5 recalls for
about $0.01, and a quiet morning with zero new recalls costs only the
$0.00005 run start. Empty runs and errors are never charged.

One honest cost note: the monitor pays for every new drug recall
saved, not just the Class I rows the alert keeps — the filter runs
after the save. If you want to pay only for Class I rows, set
`classification: "Class I"` in the input instead: the Actor then
fetches Class I recalls only, and the alert filter stays on as a
safety net. The trade-off is losing the Class II volume from your
dataset — you can no longer see what the filter skipped, or count
recalls per firm across classes.

## Limits, stated plainly

- The first run after install is a baseline: the five newest drug
  recalls are all new and `deduplicate` has nothing to compare
  against. The zero-duplicate feed starts from the second daily run.
- `deduplicate` keeps seen recall numbers for 30 days only; a recall
  first seen more than 30 days ago can be returned again if it still
  matches — in practice the daily scan ends long before that matters.
- The Actor returns recall metadata, not the FDA's full enforcement
  report. `reasonForRecall` is a one-line summary; the substance is
  in the FDA record itself — open the openFDA enforcement entry for
  the recall number to read the full detail.
- Class I recalls are rare. Most mornings this alert posts nothing,
  and some weeks the whole drug feed publishes nothing new (Dec 2–5
  produced zero new drug recalls). A quiet morning means no new
  Class I recall, not a broken workflow — check `RUN_SUMMARY` if you
  want proof the run happened: `itemsSaved: 0` with
  `chargeLimitReached: false` is a healthy quiet run.
- The feed is newest-first by report date, and the Actor returns the
  most recent matching records. A recall initiated weeks ago but only
  just reported still lands in the feed on its report date — the
  monitor catches the publication, not the initiation.
- One category per run. Watching food and device recalls too means
  three daily runs (one per category) — or three workflows with the
  same filter, one per category.
