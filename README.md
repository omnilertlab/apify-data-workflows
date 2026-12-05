# Apify Data Workflows — OmniLertLab

Ready-to-run workflows, MCP configs, and starter scripts for OmniLertLab's
public-data Actors on the [Apify Store](https://apify.com/omnilertlab).
Every Actor pulls from an official public government API — no API key, no login,
no paywall — and charges Pay-Per-Event: $0.00005 per run start plus a small
per-result fee. You only pay for validated results.

> **Affiliate note:** our Apify Affiliate application is pending, so the Store
> links below are plain links for now. They will be updated with the referral
> URL once the application is approved.

## Start with the job, not the Actor

Each guide below starts from a real B2B job, gives the exact daily-monitor
input to run, explains the signal field that does the filtering, and works
through a real example from a verified live run. Every guide ships with a
ready-to-import n8n alert workflow (daily 08:30, Slack, zero matches posts
nothing) and a real sample dataset — 5 items from a live run, nothing
fabricated — so you can test the filter before spending a run.

| The job | Guide | Alert keeps only | Sample data |
|---|---|---|---|
| Find newly funded US startups to pitch this week | [Find newly funded US startups](sec-form-d-funding/GUIDE-find-funded-startups.md) | First-time raises of $1M+ (`raisingHistory == "first-time"`) | [JSON](sec-form-d-funding/sample-dataset.json) · [CSV](sec-form-d-funding/sample-dataset.csv) |
| Spot insider buying/selling clusters on your watchlist | [Spot insider clusters](sec-form4-insider-13f/GUIDE-insider-cluster-signals.md) | Cluster buys/sells (`insiderSignal == "cluster-buy"` / `"cluster-sell"`) | [JSON](sec-form4-insider-13f/sample-dataset.json) · [CSV](sec-form4-insider-13f/sample-dataset.csv) |
| Find companies that just won their first federal contract | [Find first-time federal vendors](usaspending-federal-awards/GUIDE-new-vendor-awards.md) | New vendors (`vendorStatus == "new-vendor"`) | [JSON](usaspending-federal-awards/sample-dataset.json) · [CSV](usaspending-federal-awards/sample-dataset.csv) |
| Find EU tenders closing soon — before the deadline passes | [Find EU tenders closing soon](eu-ted-public-tenders/GUIDE-closing-soon-eu-tenders.md) | Tenders closing within 30 days (`deadlineUrgency == "urgent"` / `"soon"`) | [JSON](eu-ted-public-tenders/sample-dataset.json) · [CSV](eu-ted-public-tenders/sample-dataset.csv) |
| Find federal grants closing soon — before the deadline passes | [Find federal grants closing soon](grants-gov-opportunities/GUIDE-closing-soon-grants.md) | Grants closing within 30 days (`closingSoon == true`) | [JSON](grants-gov-opportunities/sample-dataset.json) · [CSV](grants-gov-opportunities/sample-dataset.csv) |
| Never miss a new 8-K from your watchlist | [Never miss a new 8-K](sec-edgar-filings/GUIDE-new-8k-filings.md) | New material-event filings (`filingType == "8-K"`) | [JSON](sec-edgar-filings/sample-dataset.json) · [CSV](sec-edgar-filings/sample-dataset.csv) |
| Catch a Class I FDA recall the morning it lands | [Never miss a Class I FDA recall](openfda-enforcement-recalls/GUIDE-class-i-recall-watch.md) | Class I recalls only (`classification == "Class I"`) | [JSON](openfda-enforcement-recalls/sample-dataset.json) · [CSV](openfda-enforcement-recalls/sample-dataset.csv) |
| Find trials that just opened enrolment for a watched condition | [Find newly recruiting trials](clinicaltrials-studies/GUIDE-newly-recruiting-trials.md) | Newly recruiting trials (`overallStatus == "RECRUITING"`) | [JSON](clinicaltrials-studies/sample-dataset.json) · [CSV](clinicaltrials-studies/sample-dataset.csv) |
| Never miss a new final rule from any agency | [Never miss a new final rule](federal-register-rulemaking/GUIDE-new-final-rules.md) | Final rules only (`type == "Rule"`) | [JSON](federal-register-rulemaking/sample-dataset.json) · [CSV](federal-register-rulemaking/sample-dataset.csv) |

## Actors

| Actor | Price | Workflows & starters |
|---|---|---|
| [SEC EDGAR Filings & 8-K Signals](https://apify.com/omnilertlab/sec-edgar-filings) | $0.002 per item | [sec-edgar-filings](sec-edgar-filings/) · [guide](sec-edgar-filings/GUIDE-new-8k-filings.md) |
| [FDA Enforcement Recalls — Drug, Food & Device Monitor](https://apify.com/omnilertlab/openfda-enforcement-recalls) | $0.002 per item | [openfda-enforcement-recalls](openfda-enforcement-recalls/) · [guide](openfda-enforcement-recalls/GUIDE-class-i-recall-watch.md) |
| [US Federal Spending & Contract Awards](https://apify.com/omnilertlab/usaspending-federal-awards) | $0.002 per item | [usaspending-federal-awards](usaspending-federal-awards/) · [guide](usaspending-federal-awards/GUIDE-new-vendor-awards.md) |
| [Clinical Trials Studies & Recruiting Monitor](https://apify.com/omnilertlab/clinicaltrials-studies) | $0.002 per item | [clinicaltrials-studies](clinicaltrials-studies/) · [guide](clinicaltrials-studies/GUIDE-newly-recruiting-trials.md) |
| [SEC Form 4 Insider Trades & 13F Holdings](https://apify.com/omnilertlab/sec-form4-insider-13f) | $0.002 per item | [sec-form4-insider-13f](sec-form4-insider-13f/) · [guide](sec-form4-insider-13f/GUIDE-insider-cluster-signals.md) |
| [Federal Register Rules & Notices Monitor](https://apify.com/omnilertlab/federal-register-rulemaking) | $0.002 per item | [federal-register-rulemaking](federal-register-rulemaking/) · [guide](federal-register-rulemaking/GUIDE-new-final-rules.md) |
| [EU Public Tenders & Contract Awards Monitor](https://apify.com/omnilertlab/eu-ted-public-tenders) | $0.002 per item | [eu-ted-public-tenders](eu-ted-public-tenders/) · [guide](eu-ted-public-tenders/GUIDE-closing-soon-eu-tenders.md) |
| [SEC Form D Funding Leads](https://apify.com/omnilertlab/sec-form-d-funding) | $0.002 per item | [sec-form-d-funding](sec-form-d-funding/) · [guide](sec-form-d-funding/GUIDE-find-funded-startups.md) |
| [Grants.gov Grant Opportunities](https://apify.com/omnilertlab/grants-gov-opportunities) | $0.001 per item | [grants-gov-opportunities](grants-gov-opportunities/) · [guide](grants-gov-opportunities/GUIDE-closing-soon-grants.md) |

## Use it

### n8n (daily schedule)

1. Import `<actor>/n8n-workflow.json` into n8n.
2. Set the `APIFY_TOKEN` environment variable (or an HTTP Header Auth
   credential) to your Apify token. Never paste a token into the workflow JSON.
3. Activate the workflow — it runs the Actor daily at 09:00 and fetches the
   results from the run's dataset.

### n8n (alerts) + sample datasets

Nine Actors also ship a second template, `<actor>/n8n-workflow-alert.json`,
which runs daily at 08:30, keeps only the high-value items, and posts one
Slack message (zero matches posts nothing):

- SEC Form D — only first-time raises of $1M+ (`raisingHistory == "first-time"` and `totalAmountSoldUsd >= 1000000`). See the [guide](sec-form-d-funding/GUIDE-find-funded-startups.md).
- SEC Form 4/13F — only insider clusters (`insiderSignal == "cluster-buy"` or `"cluster-sell"`). See the [guide](sec-form4-insider-13f/GUIDE-insider-cluster-signals.md).
- USAspending — only new vendors (`vendorStatus == "new-vendor"`). See the [guide](usaspending-federal-awards/GUIDE-new-vendor-awards.md).
- EU TED — only tenders closing within 30 days (`deadlineUrgency == "urgent"` or `"soon"`). See the [guide](eu-ted-public-tenders/GUIDE-closing-soon-eu-tenders.md).
- Grants.gov — only grants closing within 30 days (`closingSoon == true`). See the [guide](grants-gov-opportunities/GUIDE-closing-soon-grants.md).
- SEC EDGAR — only new 8-K filings (`filingType == "8-K"`). See the [guide](sec-edgar-filings/GUIDE-new-8k-filings.md).
- OpenFDA — only `classification == "Class I"` recalls. See the [guide](openfda-enforcement-recalls/GUIDE-class-i-recall-watch.md).
- ClinicalTrials — only `overallStatus == "RECRUITING"` studies.
- Federal Register — only final rules (`type == "Rule"`).

Each of those nine folders also holds `sample-dataset.json` — 5 real items
from a verified live run (run id in the Actor's README) — so you can test a
parser or the alert filter without spending a run. The nine guided Actors
(Form D, Form 4/13F, USAspending, EU TED, Grants.gov, SEC EDGAR, OpenFDA, ClinicalTrials, Federal Register) also ship `sample-dataset.csv`
with the same 5 rows.

### MCP (AI agents)

Add the Actor's hosted MCP URL from `<actor>/mcp-config.json` to your MCP
client (Claude Desktop, Cursor, etc.), or use the local `npx` config in the
same file. The Actor runs with limited permissions, so Apify AGI agentic
payments work with prepaid AGI tokens and no Apify account is needed.

### Python

```bash
pip install apify-client
export APIFY_TOKEN="your-apify-token"
python sec-edgar-filings/starter.py
```

### Node.js

```bash
npm install apify-client
export APIFY_TOKEN="your-apify-token"
node sec-edgar-filings/starter.js
```

## Pricing

| Event | Price |
|---|---|
| `apify-actor-start` | $0.00005 per run |
| `result-item` | $0.002 per item ($0.001 for Grants.gov) |

A 5-item run costs about $0.01. Set `maxResults` / `maxFilings` in the input
to cap the maximum cost of any single run.
