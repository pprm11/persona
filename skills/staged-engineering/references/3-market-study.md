# Stage 3: market study (prior art and benchmarks)

Reader: a reviewer deciding which existing approaches merit reuse, adaptation or further investigation for the scoped needs. Study alternatives to achieving the outcome, including the present way of working. In a series, stages 4, 5 and 6 carry a short summary and a link here.

## Skeleton

```
# Market study: prior art and benchmarks
Series: ...
## In one minute            verdict, the ask, what the market covers, what it does not, the numbers that drive decisions
## Decision frame           needs, segments, R#/AS#, disqualifiers, comparison criteria and unresolved assumptions
## Method                   one short plain paragraph with the resource ceiling and stopping reason; keep the branching ledger, inclusion/exclusion reasons and source provenance in the working layer
## Alternative landscape    families by how they solve the job; direct, indirect and status-quo alternatives; complements distinguished
## Comparison against the spine   criteria come from the sub-objectives and rules of stage 1; one row per option family, one column per sub-objective, with evidence in each cell
## Comparison by segment    candidates, criterion-level evidence, operating/commercial fit and uncertainty
## Adopted, adapted, rejected or unresolved   approach/practice · source · verdict · where in the series · why · what could change it
## Contracts and coupling of each family   which contract fields each family gives at its boundary (delivery semantics, idempotency, status query for an unknown result, versioning, auth) and which the series would build; the coupling it imposes (shared data, sync dependency, lock-in) and how hard it is to replace ([contracts-and-topology](contracts-and-topology.md))
## Public benchmarks        table: number · what it measures · source with date · label · where the series uses it
## Gaps                     what has no public number and how the test environment will measure it
## Open questions · ## Next steps
```

## How to do it

1. Define the decision before naming products. Derive the comparison criteria from stakeholder needs, intended outcomes, R# and AS#. Separate hard constraints from preferences. Explain material differences between segments rather than averaging them into one ranking. With missing predecessor stages, label the working frame and its unknowns. Preserve any user-selected approach as a scoped constraint unless the user asks to reconsider it.
2. Map how the job can be done. Consider direct offerings, indirect substitutes, the current process or doing nothing, and build/buy/reuse combinations where relevant. Human services and features already bundled with an incumbent may be alternatives. A component supplier, integration partner or channel is a complement unless it can deliver the scoped outcome itself. Name representative candidates after defining the families. Explain excluded families and avoid presenting the shortlist as an exhaustive market census.
3. Research in branches with a declared ceiling. Start with the job, segment and available terminology. Each opened source can reveal a new mechanism, category, limitation, competitor or contradiction. Record the parent question, finding, resulting child question, decision affected, next action, inclusion or exclusion reasons, and source provenance in the working layer. Prioritize the branch most likely to change eligibility or the recommendation. Deliberately look for evidence against the current favorite, such as a missing contract feature, operating failure or a cheaper adequate substitute. Use `tree-search` if available, otherwise keep this ledger directly.
4. Evaluate claims at the level needed for the decision. Record title, publisher, URL, access date, applicable plan/version/region and the passage that supports each consequential claim. Distinguish vendor claims, documented contractual capabilities, user observations and independent measurements. Mark snippet-only evidence as search-only. Multiple pages repeating one case study or press release remain one evidence lineage. A customer's measurement can establish its own result without establishing typical market performance. Missing or inaccessible evidence is unknown, not evidence of absence. Resolve material contradictions or retain conditional conclusions.
5. Compare operating and commercial fit alongside functional coverage. Use the buyer's budget, purchasing model, adoption burden and constraints, the user's outcome, and the delivery provider's ability to sustain the service where relevant. Date prices and specify the billing unit, currency, included allowance and exclusions. Normalize comparable workload scenarios including integration, migration, support, human fallback and exit costs when material. Keep a quote-only price unknown. Without volumes or credible prices, give a formula or explicit range assumptions instead of invented totals, margins or ROI. A technically adequate alternative can fail commercial fit, but each such judgment needs evidence or an explicit assumption. Do not force a business-model analysis onto a purely internal technical comparison.
6. Retain a benchmark only when a decision uses it. Check its workload, population, denominator, environment and measurement method before comparing it with another number. Vendor performance claims remain claims until corroborated for the relevant conditions. A decision-changing gap becomes a targeted validation question or experiment with a pass criterion. Stage 3 proposes that validation without claiming an implementation POC has run.
7. Close with traceability and a bounded conclusion. Map each material need/constraint to compared evidence, verdict and downstream design implication. An unresolved criterion stays unresolved. Test whether plausible changes in an uncertain input would change the shortlist or recommendation and name the evidence that would decide. Stop when the decision has adequate coverage and further relevant rounds add no decision-changing evidence, or when the ceiling is reached. Report which reason applies and the consequential branches still open. At the ceiling, qualify the conclusion rather than claiming saturation. Feed changed terminology or needs upstream through the authorized cascade.

## Method basis

Alternative families and segmentation adapt the [SBA's market research and competitive analysis, legacy page](https://legacy.sba.gov/es/guia-de-negocios/planifique-su-empresa/investigacion-de-mercado-y-analisis-competitivo), accessed 2026-11-02. At that date the current article URL redirected to a general planning page, so the supporting legacy article is retained. Criteria, uncertainty and sensitivity follow [NASA's Decision Analysis](https://www.nasa.gov/reference/6-8-decision-analysis/). Lifecycle cost and reuse considerations follow [GOV.UK's choosing technology](https://www.gov.uk/service-manual/technology/choosing-technology-an-introduction). Commercial hypotheses use [Strategyzer's Business Model Canvas](https://www.strategyzer.com/library/the-business-model-canvas) as a lens. Iterative retrieval, source lineage and explicit search limitations adapt [Cochrane's searching guidance](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04), without importing the completeness claims of a systematic review.

## Rules of the reader edition

The study shows the families compared, the evidence and the verdict. It does not tell how the search ran: no ledger of branches, no rounds, no reviewers, no tool or model names. The method section is one short paragraph that gives the ceiling and the stopping reason, in plain words.

## Diagrams required

A map of the alternative families (how each solves the job); a comparison matrix of family against sub-objective; for each adopted pattern, the shape it takes in this system (a small drawing).

## Reviewer checks (yes or no)

| # | Check |
|---|---|
| MS-1 | Criteria are the sub-objectives and rules of stage 1, not a generic list |
| MS-2 | Each family is compared against each sub-objective, with evidence |
| MS-3 | The current way of working and doing nothing are among the alternatives |
| MS-4 | Each adopted or adapted practice names where it lands in stages 4 to 6 |
| MS-5 | Each benchmark is used by a decision, with its denominator and conditions |
| MS-6 | Pattern references name the pattern and its source (a named architectural, DDD or rules-engine pattern), not just a product |
| MS-7 | Each family states the contract fields it gives, the coupling it imposes and what replacing it would change |

## Done when

The reader can explain which families solve the scoped job for each material segment, why the shortlist follows from evidence, how commercial and operating constraints change it, and what could overturn the conclusion. Every later-stage practice and decision-driving benchmark has a trace and source. The search record supports the stated stopping reason and preserves unresolved gaps.
