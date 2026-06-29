# CLAUDE.md — Freedom to Operate (FTO) Patent Analysis (Idea 212)

**Skill name:** reedom-to-operate-analysis
**Tagline:** Screens a product/technology for patent-infringement risk before launch, charts active claims and proposes design-arounds — grounded in FTO methodology.
**Cluster:** legal-compliance (compliance-gated — sub-compliance-check mandatory; not legal advice)
**Source idea:** 212
**Current phase:** Phases 0–5 complete; production-ready scaffold

## Problem This Skill Solves
Launching a product without an FTO check risks injunctions and damages from infringing live patents. This skill takes a product's technical features, searches active patents, charts claims against the features, scores infringement risk (literal + doctrine of equivalents), and proposes safe design-around options — with a mandatory disclaimer that it is informational, not a legal FTO opinion.

## Harness Flow Summary
1. **Intake** → sub-requirements-gatherer — product features, claim elements, target markets/jurisdictions.
2. **Prior-art / patent search** → sub-patent-search — find candidate in-force patents (CPC/IPC, keywords).
3. **Claim charting** → sub-claim-charting — element-by-element mapping of claims to features.
4. **Risk screen** → sub-risk-screener — infringement likelihood, blocking patents, expiry status.
5. **Compliance gate** → sub-compliance-check (MANDATORY) — disclaimer, recommend qualified counsel.
6. **Roadmap** → sub-improvement-roadmap — design-arounds, licensing, invalidity options.

## Sub-skills
- sub-requirements-gatherer.md — feature/claim-element intake.
- sub-patent-search.md — patent landscape search.
- sub-claim-charting.md — element-by-element claim chart.
- sub-risk-screener.md — infringement-risk scoring.
- sub-compliance-check.md — disclaimer + counsel referral (gate).
- sub-improvement-roadmap.md — design-around / licensing roadmap.

## Tools Required
WebSearch, WebFetch (USPTO/EPO/WIPO/Google Patents), Read, Write, Bash.

## Knowledge Sources
USPTO Patent Public Search; EPO Espacenet; WIPO PATENTSCOPE; Google Patents; CPC/IPC classification; case law on claim construction & doctrine of equivalents.

## Supporting Tools
- 	ools/knowledge_updater.py — crawls patent-office + IP-law sources weekly; deduplicates by URL hash and appends dated entries to SECOND-KNOWLEDGE-BRAIN.md.

## Active Development Tasks
- [x] Scaffold deliverables
- [x] Add jurisdiction expiry-rule table
- [x] Refine doctrine-of-equivalents heuristics
- [x] Production-grade compliance gate
- [x] Cross-cluster integration with legal-compliance (169, 131, 209)

## Reference Docs
PROJECT-detail.md, PROJECT-DEVELOPMENT-PHASE-TRACKING.md, SECOND-KNOWLEDGE-BRAIN.md.
