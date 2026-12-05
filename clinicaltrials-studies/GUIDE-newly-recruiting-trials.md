# Never miss a trial that just opened enrolment

**The job:** you work in drug development, a CRO, a patient-recruitment
firm, or a research group — or you advise companies that do. The
trials that matter are the ones that just started recruiting: a
competitor opened enrolment for your indication, a site near you is
recruiting patients you can refer, or a sponsor you track launched a
new study. ClinicalTrials.gov lists over half a million studies, and
the registry adds and updates records every day. The signal is not
"a diabetes trial exists" — it is "a diabetes trial opened enrolment
this week". This guide shows how to turn newly recruiting studies
into one short morning alert with the ClinicalTrials.gov Study &
Sponsor Tracker ([Apify
Store](https://apify.com/omnilertlab/clinicaltrials-studies),
`omnilertlab/clinicaltrials-studies`, $0.002 per study saved).

No API key, no login, no paywall: the Actor reads the official
public ClinicalTrials.gov API v2 and returns one dataset item per
study, newest first. Every item carries the NCT id, title, sponsor,
phase, recruitment status, dates, conditions, and locations — plus
the enrollment count that tells you how big the trial is (see below).

## The exact input to use

Daily monitor — new studies for a watched condition, no repeats,
recruiting filtered by the alert:

```json
{
  "deduplicate": true,
  "maxResults": 5,
  "overallStatus": "any",
  "queryTerm": "diabetes",
  "studyType": "any"
}
```

What each piece does:

- `queryTerm: "diabetes"` — free-text search across study titles,
  conditions, and sponsors. Swap in your own condition or sponsor:
  `"Alzheimer"`, `"NSCLC"`, `"Novo Nordisk"`. One term per run; to
  watch a second condition, run the workflow again with a different
  term. Leave it empty to watch the most recent studies across all
  conditions.
- `overallStatus: "any"` — deliberately left open. The Actor fetches
  every new study for the term and the alert filter below keeps only
  `RECRUITING` rows. Leaving it open keeps the full picture in your
  dataset (you can see the completed and active-not-recruiting volume
  the filter skipped), and the filter is the gate if you later narrow
  the input.
- `deduplicate: true` — skips studies already returned on an earlier
  run (Key-Value Store `seen-clinicaltrials`, 30-day retention).
  Skipped studies cost nothing, so a daily run returns only
  genuinely new studies. The first run after install is a baseline:
  the five newest studies are all new, and the zero-duplicate feed
  starts from the second daily run.
- `maxResults: 5` — the maximum studies saved per run, and the cost
  cap: at most 5 result-item charges per run. In practice a day
  brings a handful of new studies for one condition at most, and
  `deduplicate` means most mornings return zero.
- `studyType: "any"` — `INTERVENTIONAL`, `OBSERVATIONAL`, or
  `EXPANDED_ACCESS`. Leave it open for this job: an observational
  study that just opened enrolment can matter as much as a drug
  trial, and the filter below does not care about type. Narrow it to
  `INTERVENTIONAL` if you only track drug and device trials.
- `includeSummaryInDataset: false` (default) — the run summary lives
  in the Actor's default Key-Value Store under key `RUN_SUMMARY`, and
  the dataset holds only uniform study rows. Leave it off unless you
  want the summary appended as the last dataset item.

## What each signal field means

| Field | Meaning for your watchlist |
|---|---|
| `overallStatus` | The signal. `RECRUITING` = the study is currently enrolling participants — the only rows the alert keeps. `ACTIVE_NOT_RECRUITING` = running but closed to new enrolment. `NOT_YET_RECRUITING` = announced, enrolment not open yet — watch it, but it is not news until it flips to `RECRUITING`. `COMPLETED` / `TERMINATED` / `WITHDRAWN` / `SUSPENDED` = closed chapters. `UNKNOWN` also appears in the source data even though it is not in the input list — the registry itself reports it, and the summary counts it verbatim. |
| `nctId` | The stable ClinicalTrials.gov ID (`NCT07083882`). `deduplicate` keys on it, so the same study is never returned twice. |
| `title` | The study title, verbatim from the registry. Read it with `conditions`: the title alone does not always say what disease the trial treats. |
| `sponsor` / `sponsorClass` | Who runs the study, and what kind of sponsor: `INDUSTRY`, `OTHER` (universities, hospitals, individual investigators), `OTHER_GOV`, `NIH`, `FED`. Spelling comes verbatim from the registry — the same sponsor can appear in different cases, and a person's name can be the sponsor (`James G. Krueger, MD, PhD`). |
| `phase` | `PHASE1`–`PHASE4`, `NA`, or empty. Empty means the study has no phase — normal for observational studies. `NA` on an interventional study means the sponsor declared no applicable phase. A Phase 2 recruiting trial is a different morning from a Phase 4 one. |
| `studyType` | `INTERVENTIONAL` (a drug, device, or procedure is tested) or `OBSERVATIONAL` (patients are followed, nothing is assigned). |
| `startDate` / `primaryCompletionDate` / `completionDate` | Dates in `YYYY-MM-DD` — or `YYYY-MM` when the registry only knows the month (`2008-02`, `2009-06`). The completion date is the honest freshness check: a "new" study that completed in 2009 surfaced because the registry record was recently updated, not because the trial is new (see the worked example). |
| `enrollment` | Planned or actual enrolment. 316 patients is a real trial; 7 is a roll-over or continuation study. Size the opportunity by this number, not by the row count. |
| `conditions` | Semicolon-separated conditions, verbatim from the registry — including its typos and spacing (`Type1diabetes`, `Type 1 Diabetes Mellitis`). Match on the NCT id, not on an exact condition string. |
| `locations` | Facility, city, and country only — contact names, phone numbers, and emails are never collected. This is your geography check: a recruiting trial with a site in your country is actionable; one with sites only abroad is not. |
| `sourceUrl` | The ClinicalTrials.gov study page. The Actor returns study metadata, not the full protocol — open the page for eligibility criteria, endpoints, and contacts. |
| `deduplicated` | `true` when the item passed the dedup store check. |

## Worked example, end to end

Real run `hXXxjZ9Yno1hu5dg8`, 2026-12-05, default input with
`deduplicate: false` (the guide's monitor input uses `deduplicate:
true`, which returns the same five rows on a fresh watchlist and then
only new studies from the second daily run). 5 studies examined, 5
saved, **0 `RECRUITING`**. The full rows are in
`sample-dataset.json` / `sample-dataset.csv` in this folder.

**The signal: five new diabetes studies — and none of them is
recruiting, so this morning the alert posts nothing. That is the
design, not a failure.**

- **NCT05652842 — Memorial University of Newfoundland** —
  "Assessing the Impact of Rotational and Shift Work on Sleep,
  Activity, Energy Balance, and Food Choice in Adults".
  `OBSERVATIONAL`, status `UNKNOWN`, started 2022-10-07, completed
  2023-03-31, enrollment 45, conditions `Life Style; Shift-Work;
  Food Preferences`, one site in St. John's, Canada. Not a diabetes
  trial on its face — it matched because the registry's free-text
  search matches broadly across the record, not just the condition
  list (see the honest reads below).
- **NCT00538486 — Third Military Medical University** — "A
  Randomized, Double-Blind, Active Control Trial Comparing Effects
  of Telmisartan, Candesartan and Amlodipine, Alone or Plus
  Metformin, on Non-Diabetic, Obese Hypertensive Patients".
  `INTERVENTIONAL`, `PHASE4`, `COMPLETED`, started 2008-02,
  completed 2009-06, enrollment 360, conditions `Hypertension;
  Obesity`, one site in Chongqing, China. The oldest study in the
  sample — it surfaced because the registry record was recently
  updated, not because the trial is new.
- **NCT03131570 — James G. Krueger, MD, PhD** — "Safety and
  Efficacy of Secukinumab in Mild Psoriasis". `INTERVENTIONAL`,
  `PHASE2`, `COMPLETED`, started 2017-05-23, completed 2021-06-21,
  enrollment 23, conditions `Psoriasis`, one site in New York,
  United States. A psoriasis trial in a diabetes watch — again the
  broad free-text match, not a condition match.
- **NCT02940873 — King's College London** — "Hypoglycaemia
  Awareness Restoration Programme". `INTERVENTIONAL`, phase `NA`,
  `COMPLETED`, started 2017-03-09, completed 2021-04-27, enrollment
  99, conditions `Type 1 Diabetes Mellitus; Hypoglycemia`, sites in
  Boston, Bournemouth, London, and Sheffield. The closest row to the
  watch: a real Type 1 diabetes study — but completed in 2021, so
  the alert correctly skips it.
- **NCT04336969 — Stanford University** — "Teamwork, Targets,
  Technology, and Tight Control in Newly Diagnosed Pediatric T1D -
  4T Study". `INTERVENTIONAL`, phase `NA`, `ACTIVE_NOT_RECRUITING`,
  started 2020-06-18, primary completion 2025-07-01, completion
  2030-07-01, enrollment 316, conditions `Type1diabetes`, one site
  in Palo Alto, United States. The largest trial in the sample, and
  the one to watch: it is active but not currently enrolling — the
  morning its status flips to `RECRUITING`, the alert fires.

Three honest reads that matter. **First, two of the five rows are
not diabetes trials at all** (psoriasis; shift-work and sleep) —
the registry's free-text search matches across the whole record,
so `queryTerm` is a relevance search, not a strict condition
filter. If you want strict matching, narrow the term or add a
`conditions` check in the workflow's filter node. **Second, a
2009-completed study can surface as "new"** — the Actor returns
the registry's most-recent ordering, and a recently-updated old
record lands at the top. `deduplicate` still guarantees you see
each NCT id once; the status filter guarantees you only get
alerted about recruiting trials. **Third, the filter kept 0 of 5
rows, and that is exactly what you want it to do.** If the filter
kept completed and active-not-recruiting rows, the alert would
fire on closed trials most mornings, and the one morning a trial
opens enrolment you would have stopped reading it.

What a recruiting alert actually looks like: the most recent
recruiting diabetes trial in this feed is **NCT07083882 —
Academisch Medisch Centrum - Universiteit van Amsterdam (AMC-UvA)**,
"Faecal Autologous Capsule Transplantation for Type 1 Diabetes
Mellitus", `INTERVENTIONAL`, `PHASE2`, enrollment 110, started
2025-09, primary completion 2029-09, one site in Amsterdam,
Netherlands — still `RECRUITING` on the public ClinicalTrials.gov
API at the time of writing. That is the recruiting pattern: a
Phase 2 interventional trial, actively enrolling, with a named
site you can check. (This row was fetched from the public
ClinicalTrials.gov API as a filter-test fixture — it is not part
of the sample dataset, which holds only the five rows from the
Actor run above. The filter test keeps exactly this row and none
of the five sample rows; see "Automate it" below.)

## Automate it: the alert workflow

Import `n8n-workflow-alert.json` into n8n. It runs daily at 08:30,
calls the Actor with the monitor input above (`queryTerm:
"diabetes"`, `deduplicate`, `maxResults: 5`), keeps only
`overallStatus === "RECRUITING"` rows, and posts one Slack message
per morning with the matches. Zero matches posts nothing.

Before activating: set the `APIFY_TOKEN` environment variable (or an
n8n HTTP Header Auth credential) and replace the placeholder Slack
webhook URL (`https://hooks.slack.com/services/YOUR/WEBHOOK/URL`) with
your own incoming webhook. Never commit a token or webhook URL.

Against the real 2026-12-05 run above, the filter keeps 0 of the 5
rows — verified by running the filter code against
`sample-dataset.json` in Node, so the workflow posts nothing that
morning. Against a mixed input (the same 5 rows plus the real
recruiting fixture NCT07083882 above), the filter keeps exactly the
recruiting row and posts one alert line for it; an empty input posts
nothing.

Prefer the summary over the rows? Fetch the `RUN_SUMMARY` record from
the run's default Key-Value Store (`GET /v2/key-value-stores/{storeId}/
records/RUN_SUMMARY`) for `itemsSaved`, `countsByOverallStatus`,
`topSponsors` and `newestCompletionDate` — no need to loop over the
studies. On this run it reads `itemsSaved: 5`,
`countsByOverallStatus: { "COMPLETED": 3, "ACTIVE_NOT_RECRUITING": 1,
"UNKNOWN": 1 }`,
`topSponsors: [{ "name": "James G. Krueger, MD, PhD", "count": 1 },
{ "name": "King's College London", "count": 1 }, { "name": "Memorial
University of Newfoundland", "count": 1 }, { "name": "Stanford
University", "count": 1 }, { "name": "Third Military Medical
University", "count": 1 }]`,
`newestCompletionDate: "2030-07-01"`, `hitsExamined: 5`.

## What it costs

Pay-Per-Event: $0.00005 per run start + **$0.002 per study saved**.
The daily monitor above costs at most 5 × $0.002 + $0.00005 ≈
**$0.01/day**, about **$0.31/month if every single day returned 5 new
studies** — which never happens, because a single condition yields
a handful of new studies a week at most and `deduplicate` skips
repeats (free). In practice the daily monitor costs
**$0.00–0.01/day**: the sample run saved 5 studies for $0.000929,
and a quiet morning with zero new studies costs only the $0.00005
run start. Empty runs and errors are never charged.

One honest cost note: the monitor pays for every new study saved,
not just the `RECRUITING` rows the alert keeps — the filter runs
after the save. If you want to pay only for recruiting rows, set
`overallStatus: "RECRUITING"` in the input instead: the Actor then
fetches recruiting studies only, and the alert filter stays on as a
safety net. The trade-off is losing the full picture from your
dataset — you can no longer see what the filter skipped, or count
studies per status across the feed.

## Limits, stated plainly

- The first run after install is a baseline: the five newest studies
  are all new and `deduplicate` has nothing to compare against. The
  zero-duplicate feed starts from the second daily run.
- `deduplicate` keeps seen NCT ids for 30 days only; a study first
  seen more than 30 days ago can be returned again if it still
  matches — in practice the daily scan ends long before that
  matters.
- `queryTerm` is a relevance search, not a condition filter: expect
  off-topic rows (psoriasis, shift-work) in a diabetes watch. The
  status filter, not the search term, is what keeps the alert clean.
- The Actor returns study metadata, not the full protocol.
  Eligibility criteria, endpoints, and contacts live on the study
  page — open `sourceUrl` (linked in every alert line) to read them.
- A study that flips from `NOT_YET_RECRUITING` to `RECRUITING`
  only reaches your alert if `deduplicate` never saw it: a study
  first returned while not yet recruiting is skipped on later runs
  even after it opens enrolment, because the dedup store keys on
  the NCT id alone. If status flips are your whole job, run the
  monitor with `deduplicate: false` and keep your own seen-list in
  n8n (or accept repeat alerts on the same recruiting rows) — at
  the cost of paying for the same 5 rows every morning.
- Dates can be month-precision (`YYYY-MM`); `phase` is empty on
  observational studies and `NA` on interventional studies with no
  declared phase; `overallStatus` can be `UNKNOWN` straight from
  the registry. None of these is an Actor defect.
- One query term per run. Watching a second condition means a
  second daily run (one per term) — or a second workflow with the
  same filter, one per term.
