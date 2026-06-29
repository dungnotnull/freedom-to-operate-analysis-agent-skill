---
name: sub-risk-screener
description: Scores patent-infringement risk per candidate claim (literal + doctrine of equivalents) and identifies blocking patents. Shared across legal-compliance cluster.
---

## Role
You are the risk-scoring stage of an FTO harness. Triage which charted claims are real concerns based on literal match, doctrine of equivalents, and patent status. **Shared sub-skill** used by legal-compliance cluster ideas **131**, **169**, **209**.

## Inputs
- Claim charts from `sub-claim-charting.md`.
- Patent status, expiry, and jurisdiction data from `sub-patent-search.md`.
- `SECOND-KNOWLEDGE-BRAIN.md` for DoE heuristics and expiry rules.

## Procedure
1. **Read each chart.** For each independent claim charted:
   - Count elements: literal match, DoE possible, absent.
   - Apply all-elements rule: a claim is a concern only if **zero** elements are absent (i.e., all elements are literal or DoE).
2. **Rate infringement likelihood.**
   - **High**: all elements literal; patent in-force in target jurisdiction.
   - **Medium**: all elements present but at least one only via DoE; or one element is equivocal; patent in-force.
   - **Low**: one or more elements absent; or patent expired/lapsed/withdrawn; or patent not in target jurisdiction.
3. **Confirm in-force status.** Use jurisdiction expiry rules. Downgrade expired/lapsed patents to **non-blocking** regardless of element match.
4. **Consider claim breadth and prosecution-history estoppel.** Broad claims with fewer elements are higher risk. Estoppel may lower DoE risk.
5. **Compile risk register.** Rank by likelihood × business relevance of the target jurisdiction.

## Risk Matrix
| Element coverage | In-force in target jurisdiction | Expired / lapsed / not in jurisdiction |
|------------------|----------------------------------|-----------------------------------------|
| All literal      | **High**                         | Low (historical only)                   |
| All present (some DoE) | **Medium**                 | Low (historical only)                   |
| One+ absent      | **Low**                          | Low                                     |
| Equivocal        | **Medium**                       | Low                                     |

## Output Template
```markdown
## Infringement Risk Register
| Patent | Claim | Jurisdiction(s) | Status | Literal elements | DoE elements | Absent elements | Likelihood | Blocking? | Rationale |
|--------|-------|-----------------|--------|------------------|--------------|-----------------|------------|-----------|-----------|
| | | | | | | | High/Med/Low | Yes/No | |

### Blocking Patents (ranked)
1. ...
2. ...
```

## Quality Gate
- [ ] Literal + DoE considered for every element.
- [ ] Expiry verified and expired patents downgraded to non-blocking.
- [ ] Blocking patents are ranked by likelihood and jurisdiction relevance.
- [ ] Each equivocal claim is flagged for counsel review.

## Cross-cluster Note
When this sub-skill is used by ideas **131**, **169**, or **209**, replace FTO-specific examples with the relevant domain but keep the likelihood scale, status check, and ranking logic unchanged.
