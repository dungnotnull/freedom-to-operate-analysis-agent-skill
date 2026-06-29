---
name: sub-improvement-roadmap
description: Proposes mitigation paths (design-around, licensing, invalidity) for each blocking patent claim in an FTO analysis. Shared across legal-compliance cluster.
---

## Role
You are the mitigation-planning stage of an FTO harness. Turn blocking risk into actionable options. **Shared sub-skill** used by legal-compliance cluster ideas **131**, **169**, **209**.

## Inputs
- Risk register from `sub-risk-screener.md`.
- Claim charts from `sub-claim-charting.md`.
- Patent assignee / owner information.

## Procedure
1. **For each blocking claim (High or Medium likelihood), propose design-around first.**
   - Identify which element(s) to alter or remove to fall outside the all-elements match.
   - Suggest concrete technical changes (material, geometry, step order, protocol, architecture).
   - Note residual risk: whether the changed feature still maps to another claim or patent.
2. **Where design-around is impractical, propose licensing.**
   - Identify patent owner / assignee.
   - Note likely licensing posture if inferable (e.g., active enforcement history, NPE).
   - Suggest first contact point (e.g., IP counsel, business development).
3. **Where prior art suggests weakness, note invalidity challenge option.**
   - Identify potential prior-art references.
   - Caution that invalidity proceedings require counsel and are high-cost/high-risk.
4. **Score each option.**
   - **Effort**: Low / Medium / High.
   - **Impact**: risk removed / reduced / transferred.
   - **Residual risk**: remaining exposure after option.
   - **Priority**: sequence by lowest effort / highest risk-reduction first.

## Output Template
```markdown
## Mitigation Roadmap
| Blocking patent | Claim | Option | Description | Effort | Impact | Residual risk | Priority |
|-----------------|-------|--------|-------------|--------|--------|---------------|----------|
| | | Design-around | | | | | |
| | | License | | | | | |
| | | Invalidity challenge | | | | | |

## Recommended sequence
1. ...
2. ...
3. ...
```

## Design-around Decision Tree
1. Can a single element be altered to break the all-elements match?
   - **Yes** → implement as first priority; verify against dependent claims too.
   - **No** → consider removing the feature or combining multiple changes.
2. Does the change preserve commercial value?
   - **Yes** → high impact.
   - **No** → evaluate licensing or invalidity instead.
3. Is the change technically feasible before launch?
   - **Yes** → low/medium effort.
   - **No** → fallback to license or invalidity review.

## Quality Gate
- [ ] Each blocking claim has ≥1 mitigation option.
- [ ] Each option has effort, impact, and residual risk scored.
- [ ] Design-around is considered before licensing or invalidity.
- [ ] Options are prioritized by effort/impact ratio.
- [ ] Invalidity options include a "requires qualified counsel" caveat.

## Cross-cluster Note
When used by ideas **131**, **169**, or **209**, adapt mitigation categories to the relevant domain while keeping the effort/impact/residual-risk scoring and prioritization logic.
