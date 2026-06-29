# SECOND-KNOWLEDGE-BRAIN — Freedom to Operate (FTO) Analysis

## Core Concepts & Frameworks
- **FTO analysis** — determining whether making/using/selling a product would infringe in-force patents in target jurisdictions; distinct from patentability.
- **All-elements rule** — infringement requires every element of at least one claim to be present (literally or by equivalents).
- **Claim construction** — interpreting claim scope (intrinsic evidence first: claims, spec, prosecution history).
- **Doctrine of Equivalents (DoE)** — infringement even without literal match if differences are insubstantial (function-way-result).
- **Patent status** — only in-force patents block; check grant date, maintenance/renewal fees, expiry (~20y from filing), lapses.
- **Patent landscaping** — CPC/IPC classification + keyword + assignee + citation search.
- **Mitigations** — design-around, license, invalidity challenge (prior art), cross-license.

## Jurisdiction Expiry Rule Reference
| Jurisdiction | Standard term | Adjustment notes | Maintenance/annuity |
|--------------|---------------|------------------|----------------------|
| US (USA) | 20 years from earliest filing | Patent Term Adjustment (PTA) for USPTO delay; possible PTE for regulatory delay | Maintenance fees due at 3.5, 7.5, 11.5 years; lapse if unpaid |
| EP (EPO) | 20 years from filing | Extensions (SPC) for pharmaceuticals; validation in each designated state | Annual renewal fees to national offices after grant |
| CN (China) | 20 years from filing | No PTA; possible term extension for pharmaceuticals under certain rules | Annual fees from grant/3rd year; may be restored within 6 months surcharge |
| JP (Japan) | 20 years from filing | Possible extension for pharmaceuticals/agrochemicals (PTE) | Annual renewal fees; may be restored within 6 months surcharge |
| KR (South Korea) | 20 years from filing | Possible extension for regulatory approval | Annual fees from registration |
| WO (PCT) | No direct patent | Enters national phase at 30/31 months; term governed by national law | N/A |

**Rule of thumb:** if `today > filing_date + 20 years + PTA/PTE/SPC`, the patent is likely expired (subject to confirmation of maintenance payments).

## Key Reference Frameworks (citable)
| Framework | Source | Use |
|-----------|--------|-----|
| All-elements rule / DoE | US case law (Warner-Jenkinson) | Infringement test |
| Claim construction | Phillips v. AWH | Scope interpretation |
| Graver Tank DoE test | function-way-result equivalents | DoE analysis |
| Prosecution-history estoppel | Festo Corp. v. Shoketsu Kinzoku Kogyo Kabushiki Co. | Limits DoE scope |
| CPC classification | EPO/USPTO | Search structuring |
| PCT/national phase | WIPO | Jurisdiction mapping |

## Key Research / References
| Title | Source | Year | Link | Relevance |
|-------|--------|------|------|-----------|
| WIPO IP Handbook | WIPO | ongoing | wipo.int | FTO & patent basics |
| Patent Public Search guide | USPTO | ongoing | uspto.gov | Search methodology |
| Espacenet search guide | EPO | ongoing | worldwide.espacenet.com | EP/global search |
| PATENTSCOPE help | WIPO | ongoing | patentscope.wipo.int | PCT/national search |
| CPC scheme | EPO/USPTO | ongoing | cooperativepatentclassification.org | Classification |

## State-of-the-Art Methods & Tools
USPTO Patent Public Search; Espacenet; PATENTSCOPE; Google Patents; AI semantic patent search; citation-graph landscaping.

## Authoritative Data Sources
ppubs.uspto.gov; worldwide.espacenet.com; patentscope.wipo.int; patents.google.com; CPC scheme (cooperativepatentclassification.org).

## Analytical Frameworks
Feature→claim-element decomposition; element-by-element claim chart; risk matrix (claim breadth × element match × status); mitigation decision tree.

## Doctrine-of-Equivalents Heuristics (production use)
1. Apply **function-way-result** (Graver Tank): accused product performs substantially the same function, in substantially the same way, to achieve substantially the same result.
2. Check for **prosecution-history estoppel**: if the applicant surrendered scope during prosecution to overcome a rejection, DoE may be barred.
3. Check **all-elements rule still applies** at the element level: each missing element must have an equivalent substitute; if any element has no equivalent, the claim is not literally/DoE infringed.
4. Note jurisdiction-specific DoE limits (e.g., US: substantial; UK: purposive construction; Germany: equivalence under Schneidmesser's questions).
5. Flag **known interchangeability** at the time of infringement as strong DoE indicator.

## Self-Update Protocol
`knowledge_updater.py` weekly: crawl patent-office bulletins + IP case-law summaries; dedup by URL hash; append below.

## Knowledge Update Log
- 2026-06-18 — Seed: FTO methodology, all-elements/DoE, search DBs captured.
