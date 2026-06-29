# PROJECT-detail.md — Freedom to Operate (FTO) Patent Analysis

## Executive Summary
A harness that performs a structured, informational Freedom-to-Operate screen: it decomposes a product into claim-relevant features, searches in-force patents across major offices, charts claims element-by-element, scores infringement risk (literal + doctrine of equivalents), and proposes design-arounds, licensing, or invalidity paths. Every analysis ends with a mandatory disclaimer and a recommendation to engage qualified patent counsel for a formal opinion.

## Problem Statement
FTO is a specialized, expensive legal exercise. Startups and product teams need an early, structured first-pass to triage risk and inform R&D direction before paying for a formal opinion — without mistaking the output for legal advice.

## Target Users & Use Cases
- **Hardware/software startup** — "Does our new device risk infringing live patents?" → claim charts + risk.
- **Product manager** — "Which features are riskiest pre-launch?" → element-level risk register.
- **R&D lead** — "Suggest design-arounds for this blocking claim." → roadmap.
- **IP counsel (triage)** — "Pre-screen the landscape before I open a formal FTO." → patent shortlist + charts.
- **Investor DD** — "Is there obvious FTO risk in this portfolio?" → high-level risk summary.

## Harness Architecture
```
/freedom-to-operate-analysis
  Stage 1 Intake        → sub-requirements-gatherer  → feature/element list + jurisdictions
  Stage 2 Search        → sub-patent-search          → candidate in-force patents
  Stage 3 Charting      → sub-claim-charting         → element-by-element charts
  Stage 4 Risk          → sub-risk-screener          → infringement risk register
  Stage 5 Compliance    → sub-compliance-check (REQ) → disclaimer + counsel referral
  Stage 6 Roadmap       → sub-improvement-roadmap    → design-around/license/invalidity
```

## Full Sub-Skill Catalog
| Sub-skill | Purpose | Inputs | Outputs | Tools | Quality gate |
|-----------|---------|--------|---------|-------|--------------|
| requirements-gatherer | Decompose product | user | feature/element list | Read | Features expressed as claim-comparable elements |
| patent-search | Find live patents | features, class | candidate patents | WebFetch | Each result has status + jurisdiction |
| claim-charting | Map claims↔features | patents, features | charts | WebFetch | Element-by-element, independent claims |
| risk-screener | Score risk | charts | risk register | — | Literal + DoE considered; expiry checked |
| compliance-check | Disclaimer/referral | all | disclaimer | — | Disclaimer present; counsel recommended |
| improvement-roadmap | Mitigations | risk register | roadmap | — | Each blocking claim has ≥1 option |

## Skill File Format Specification
Standard Claude skill format. See `skills/main.md`.

## E2E Execution Flow
Intake → search → chart → risk → compliance (always) → roadmap. Fallback to cached brain if patent DBs unavailable (flag incompleteness — never imply exhaustive search). Error: vague features → request technical spec.

## SECOND-KNOWLEDGE-BRAIN Integration
`knowledge_updater.py` crawls patent-office bulletins + IP case law; dated append.

## Quality Gates
- Each candidate patent: number, status (in-force/expired/pending), jurisdiction.
- Claim charts element-by-element on independent claims.
- Risk considers literal infringement + doctrine of equivalents + expiry.
- Disclaimer present; formal counsel recommended.
- Search limitations explicitly stated (not exhaustive).

## Test Scenarios
See `tests/test-scenarios.md` (6 scenarios) and `tests/test_runner.py` (automated validation harness).

## Key Design Decisions
1. Never claim an exhaustive/definitive FTO — always informational.
2. Element-by-element charting is mandatory (all-elements rule).
3. Expiry/lapse status checked — expired patents are not blocking.
4. Design-around proposed before licensing.
5. Hard disclaimer + counsel referral on every output.

## Shared Components
- `sub-compliance-check.md` is reused by legal-compliance cluster ideas **131**, **169**, and **209**.
- `sub-risk-screener.md` is reused by legal-compliance cluster ideas **131**, **169**, and **209**.
- `sub-improvement-roadmap.md` is reused by legal-compliance cluster ideas **131**, **169**, and **209**.
