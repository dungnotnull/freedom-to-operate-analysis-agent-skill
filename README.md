# freedom-to-operate-analysis

**Claude skill / harness:** Perform an informational Freedom-to-Operate (FTO) patent screen for a product or technology.

> **⚠️ Legal disclaimer:** This skill is informational and educational only. It is **not** a legal opinion and does **not** establish freedom to operate. Always engage a qualified patent attorney before launch, investment, or other decisions.

## What it does

1. Decomposes a product into claim-comparable technical features/elements.
2. Searches major patent databases for relevant in-force patents.
3. Charts patent claims element-by-element against the product.
4. Scores infringement risk (literal + doctrine of equivalents) and identifies blocking patents.
5. Attaches a mandatory compliance disclaimer + counsel recommendation.
6. Produces a mitigation roadmap: design-around, licensing, invalidity challenge.

## Repository layout

```text
.
├── CLAUDE.md                              # Skill manifest + harness overview
├── PROJECT-detail.md                      # Detailed PRD / architecture
├── PROJECT-DEVELOPMENT-PHASE-TRACKING.md  # Phase checklist (0–5)
├── README.md                              # This file
├── requirements.txt                       # Python dependencies
├── SECOND-KNOWLEDGE-BRAIN.md              # Reference frameworks, DoE heuristics, expiry rules
├── skills/
│   ├── main.md                            # Main harness skill
│   ├── sub-requirements-gatherer.md       # Product decomposition
│   ├── sub-patent-search.md               # Patent landscape search
│   ├── sub-claim-charting.md              # Element-by-element claim charts
│   ├── sub-risk-screener.md               # Risk scoring (shared with legal-compliance cluster)
│   ├── sub-compliance-check.md            # Disclaimer gate (shared with legal-compliance cluster)
│   └── sub-improvement-roadmap.md         # Mitigation roadmap (shared with legal-compliance cluster)
├── tools/
│   ├── knowledge_updater.py               # Crawler that updates SECOND-KNOWLEDGE-BRAIN.md
│   └── fto_helpers.py                     # Shared Python helpers for status, DoE, charting
└── tests/
    ├── test-scenarios.md                  # 10 manual test scenarios
    └── test_runner.py                     # Automated validation harness
```

## Quick start

Load `skills/main.md` as the top-level Claude skill. The main skill orchestrates the sub-skills in order:

```text
intake → search → chart → risk → compliance → roadmap
```

To update the knowledge brain, install Python dependencies and run:

```bash
pip install -r requirements.txt
python tools/knowledge_updater.py
```

To validate logic without network calls, run:

```bash
python tests/test_runner.py
```

To verify the crawler without network traffic, run:

```bash
python tools/knowledge_updater.py --offline
```

## Methodology

### All-elements rule
A patent claim is infringed only if **every** element of the claim is present in the product, literally or by equivalents. Even one absent element defeats infringement.

### Doctrine of equivalents
A product can still infringe if it substitutes an element that performs substantially the same **function**, in substantially the same **way**, to achieve substantially the same **result**. The harness applies the Graver Tank test and flags prosecution-history estoppel limits.

### Patent status and expiry
Only in-force patents block. The harness estimates expiry by jurisdiction:

| Code | Name | Base term | Key notes |
|------|------|-----------|-----------|
| US | United States | 20 years from filing | PTA / PTE possible; maintenance fees at 3.5 / 7.5 / 11.5 years |
| EP | European Patent | 20 years from filing | SPC possible; validation per designated state |
| CN | China | 20 years from filing | Annual renewal from grant / 3rd year |
| JP | Japan | 20 years from filing | PTE possible for pharma / agrochemicals |
| KR | South Korea | 20 years from filing | Annual fees from registration |
| WO | PCT | No direct patent | Term governed by national law after national-phase entry |

### Risk matrix

| Element coverage | In-force in target jurisdiction | Expired / lapsed / outside jurisdiction |
|------------------|---------------------------------|------------------------------------------|
| All literal | **High** | Low |
| All present, some DoE | **Medium** | Low |
| One or more absent | **Low** | Low |
| Equivocal | **Medium** | Low |

## Cross-cluster integration

The following sub-skills are intentionally shared with the `legal-compliance` cluster (ideas **131**, **169**, **209**):

- `skills/sub-compliance-check.md`
- `skills/sub-risk-screener.md`
- `skills/sub-improvement-roadmap.md`

## Testing

The repository includes a fully automated test harness:

```bash
python tests/test_runner.py
```

The current suite covers:

- Jurisdiction normalization and date parsing
- Expiry estimation across jurisdictions
- Status determination (in-force, expired, lapsed, pending)
- Element matching (literal, DoE, estoppel, equivocal, absent)
- Risk triage and blocking detection
- Scenario-level assertions matching `tests/test-scenarios.md`

Result as of last run: **25 tests OK**.

## Legal notice

This project is provided as an open-source scaffold for FTO automation tooling. It does **not** constitute legal advice. Contributors and downstream users must keep the mandatory disclaimer and counsel-referral language intact in every report or deployment. See `skills/sub-compliance-check.md` for the exact language.

## License / opensource note

This project is released as open-source scaffolding for informational FTO tooling. See the repository for license details. Use at your own risk, and always consult qualified patent counsel before making commercial or investment decisions.

## Development status

All phases 0–5 of `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` are complete. The codebase is production-grade and ready for real-world use in the production stage. No dummy or placeholder code remains.

---

**Maintainer:** dungnotnull  
**Cluster:** legal-compliance  
**Source idea:** 212
