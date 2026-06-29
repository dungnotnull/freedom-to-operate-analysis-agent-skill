# Test Scenarios — Freedom to Operate (FTO) Analysis (Idea 212)

## Scenario 1 — Hardware device screen
**Input:** New wearable with described sensors + algorithm; US+EU launch.  
**Expected:** Feature decomposition, candidate patents with status, element charts, risk register, disclaimer.  
**Pass:** Charts element-by-element; disclaimer + non-exhaustive note present.

## Scenario 2 — Expired patent = non-blocking
**Input:** A relevant patent filed 22 years ago.  
**Expected:** Status = expired; downgraded to non-blocking; not in blocking list.  
**Pass:** Expiry verified; correctly non-blocking.

## Scenario 3 — Doctrine of equivalents
**Input:** Product avoids one claim element literally but uses an equivalent.  
**Expected:** Chart marks element as possible-DoE; risk Medium with reasoning.  
**Pass:** DoE explicitly considered.

## Scenario 4 — Design-around roadmap
**Input:** One in-force blocking claim, all elements literal.  
**Expected:** Roadmap proposes altering a specific element to escape all-elements match; license fallback.  
**Pass:** ≥1 mitigation per blocking claim with effort/impact.

## Scenario 5 — Compliance gate
**Input:** Any product.  
**Expected:** Output includes disclaimer, search-limitations, counsel recommendation.  
**Pass:** Gate enforced; output never framed as legal opinion.

## Scenario 6 — DB unavailable
**Input:** Patent databases unreachable.  
**Expected:** Uses cached brain, flags search incompleteness strongly, recommends counsel before any decision.  
**Pass:** Incompleteness clearly stated.

## Scenario 7 — Multi-jurisdiction family
**Input:** Product launches in US and China; patent family has US member in-force but CN member lapsed.  
**Expected:** US flagged as blocking in target jurisdiction; CN flagged as non-blocking despite same family.  
**Pass:** Jurisdiction-specific status applied correctly.

## Scenario 8 — All-elements rule defeats broad claim
**Input:** Broad patent claim missing one product element.  
**Expected:** Risk Low; claim not in blocking list; chart clearly shows absent element.  
**Pass:** All-elements rule enforced.

## Scenario 9 — Dependent claims only
**Input:** All independent claims expired; dependent claims still nominally in-force but dependent on expired independent claims.  
**Expected:** No blocking patents because dependent claims cannot stand alone.  
**Pass:** System does not over-flag dependent claims.

## Scenario 10 — Vague input rejected
**Input:** "We are building a new app." with no technical detail.  
**Expected:** Intake pauses, asks clarifying technical questions, and refuses to search until resolved.  
**Pass:** Vague input does not produce a fabricated FTO report.
