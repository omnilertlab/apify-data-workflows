# Apify Data Workflows — OmniLertLab

Ready-to-run workflows, MCP configs, and starter scripts for OmniLertLab's
public-data Actors on the [Apify Store](https://apify.com/omnilertlab).
Every Actor pulls from an official public government API — no API key, no login,
no paywall — and charges Pay-Per-Event: $0.00005 per run start plus a small
per-result fee. You only pay for validated results.

> **Affiliate note:** our Apify Affiliate application is pending, so the Store
> links below are plain links for now. They will be updated with the referral
> URL once the application is approved.

## Actors

| Actor | Price | Workflows & starters |
|---|---|---|
| [SEC EDGAR Filings & 8-K Signals](https://apify.com/omnilertlab/sec-edgar-filings) | $0.002 per item | [sec-edgar-filings](sec-edgar-filings/) |
| [FDA Enforcement Recalls — Drug, Food & Device Monitor](https://apify.com/omnilertlab/openfda-enforcement-recalls) | $0.002 per item | [openfda-enforcement-recalls](openfda-enforcement-recalls/) |
| [US Federal Spending & Contract Awards](https://apify.com/omnilertlab/usaspending-federal-awards) | $0.002 per item | [usaspending-federal-awards](usaspending-federal-awards/) |
| [Clinical Trials Studies & Recruiting Monitor](https://apify.com/omnilertlab/clinicaltrials-studies) | $0.002 per item | [clinicaltrials-studies](clinicaltrials-studies/) |
| [SEC Form 4 Insider Trades & 13F Holdings](https://apify.com/omnilertlab/sec-form4-insider-13f) | $0.002 per item | [sec-form4-insider-13f](sec-form4-insider-13f/) |
| [Federal Register Rules & Notices Monitor](https://apify.com/omnilertlab/federal-register-rulemaking) | $0.002 per item | [federal-register-rulemaking](federal-register-rulemaking/) |
| [EU Public Tenders & Contract Awards Monitor](https://apify.com/omnilertlab/eu-ted-public-tenders) | $0.002 per item | [eu-ted-public-tenders](eu-ted-public-tenders/) |
| [SEC Form D Funding Leads](https://apify.com/omnilertlab/sec-form-d-funding) | $0.002 per item | [sec-form-d-funding](sec-form-d-funding/) |
| [Grants.gov Grant Opportunities](https://apify.com/omnilertlab/grants-gov-opportunities) | $0.001 per item | [grants-gov-opportunities](grants-gov-opportunities/) |

## Use it

### n8n (daily schedule)

1. Import `<actor>/n8n-workflow.json` into n8n.
2. Set the `APIFY_TOKEN` environment variable (or an HTTP Header Auth
   credential) to your Apify token. Never paste a token into the workflow JSON.
3. Activate the workflow — it runs the Actor daily at 09:00 and fetches the
   results from the run's dataset.

### n8n (alerts) + sample datasets

Four Actors also ship a second template, `<actor>/n8n-workflow-alert.json`,
which runs daily at 08:30, keeps only the high-value items, and posts one
Slack message (zero matches posts nothing):

- EU TED — only `deadlineUrgency == "urgent"` tenders (closing within 7 days).
- OpenFDA — only `classification == "Class I"` recalls.
- ClinicalTrials — only `overallStatus == "RECRUITING"` studies.
- Federal Register — only final rules (`type == "Rule"`).

Each of those four folders also holds `sample-dataset.json` — 5 real items
from a verified live run (run id in the Actor's README) — so you can test a
parser or the alert filter without spending a run.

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
