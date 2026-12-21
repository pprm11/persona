# Three gates per stage: well written, correct, optimized

A stage closes only when it passes all three. They are different questions, with different reviewers, and one does not cover another: the text can be impeccable and the design wrong; the design can be right and too expensive or too complicated. The user's rule: it is not enough to be well written, the solution must be correct and well written, and also optimized.

| Gate | Question | Reviewer | Evidence that counts |
|---|---|---|---|
| **Well written** | Can a cold reader understand, check and decide without asking? | A mid-tier advisor applying the `artifact-routing` writing rules + a cold reader (another advisor, no context) | The cold reader's answers to the stage checklist; `preserve.py`; traceability; a source on every number |
| **Correct** | Does it do what it must, including when something goes wrong? | An adversarial top-tier advisor per area + a second opinion from another provider or harness | Counterexample, script that explores interleavings, recomputation, POC with a negative control, official documentation with URL and date |
| **Optimized** | Is it the simplest and cheapest way to give the same guarantees, including swapping the technology or removing the piece? | A top-tier advisor asking "what can be removed, merged or made cheaper" + a measurement script | Before and after numbers (cost, calls per message, latency per hop, nodes, tests), the simpler alternative tested and why it loses |

The three gates apply to everything, and two outputs are checked in all three without exception: the contract at every boundary and the topology with its coupling ([contracts-and-topology](contracts-and-topology.md)). Well written: a cold reader can state, for any boundary, its operation, errors, idempotency, timeout and owner. Correct: each contract holds under timeout, duplicate, out-of-order delivery and an unknown result. Optimized: each coupling is the weakest that meets the requirement, and the decoupling check shows which parts change when one is replaced. Every other section of a template is replaceable when a cheaper form gives the same guarantee; these two are not.

Pass rule, the same for the three: zero *blocking* findings; each *major* fixed or accepted by the owner as a limit L# with a reason; *minor* becomes an item in the README. A fix that touched a stage reruns the gate of that area and the cascade of the following stages. If the number of blocking findings does not drop for 2 rounds, stop and show the numbers to the user.

Finding format (all three gates): Id · Gate · Severity · Where (file, section, ID) · What · Evidence · Smallest fix. A conflict with a team decision becomes a question for the owners, never a correction. Each reviewer closes with "Checked and passes": what was verified and passed, so it is clear what was covered.

## Reader-edition gate

A fourth check runs on every stage before it closes, because well-written content can still read as machine-made: run `scripts/check_page.py` on the reader page and reader Markdown if one exists, and `scripts/check_spine.py` on the working Markdown of the series so far. Pass `--stage <stage>` to `check_page.py` so it fails a page without its contracts section, or, for the as-is, HLA and HLD, without its topology and coupling section. A cold reader seeing only the page answers [reader-edition](reader-edition.md) checks RE-1 to RE-12. A separate coherence reviewer receives the working Markdown, spine file and consecutive stages and answers [spine](spine.md) checks SP-1 to SP-12. Each stage also has its own yes or no checks at the end of its template. Stop and show numbers when findings do not drop for 2 rounds.

At series end, the coherence reviewer follows the upstream items through all applicable stages, including nonconsecutive dependencies, and applies SP-1 to SP-12. Record locations, evidence and dispositions in the working trace; distinguish justified exclusions from gaps and unresolved conflicts. Fix and recheck within scope, or carry owner decisions and limitations openly. A lexical pass alone cannot close this review.

## Criteria per stage

### 1 Problem domain
- **Well written**: "In one minute" with answer and ask; domain vision in five sentences; a domain story or event timeline and a subdomain map as drawn diagrams; MECE sub-objectives with a formula per indicator; rules with source, example and near miss; glossary with the team's own terms, "is" and "is not", and one term per concept; every R# in EARS with BCP 14; each Q# with an owner and the effect of each answer; a cold reader answers "what must be true and how do we know".
- **Correct**: requirements trace from evidenced needs or explicit assumptions through goals to observable acceptance checks. Buyer, user, operator and provider outcomes are distinguished where they differ. Counterexamples cover materially different scoped workflows and incentive conflicts. Each AC would fail if the requirement broke. When a criterion depends on statistical inference, justify its design, thresholds and sample from the decision and available volume. Assumptions the as-is may overturn are marked.
- **Optimized**: no requirement without a goal or decision behind it (gold plating leaves or becomes a non-goal); scope cut by value; each AC is the cheapest observable signal that proves the requirement; questions ordered by how much they unlock.

### 2 As-is
- **Well written**: state words with one meaning; every statement tagged; "what this means for the design" as AS# constraints; a cold reader knows where each piece runs.
- **Correct**: each fact reproduces from its tag (file at the commit, read command); NOT VERIFIED only where no check was possible, with the command that would verify it; no stage 1 assumption contradicted without a question; the recheck did not change the main facts.
- **Optimized**: depth of checking proportional to how much the fact changes a decision (a fact that changes nothing gets no expensive check); the cheapest, read-only check; the stage carries the summary and points to the full report instead of repeating it.

### 3 Market study
- **Well written**: each practice with source, date and label; adopted / adapted / rejected / unresolved table with "where in the series" and "why".
- **Correct**: reopened sources support the decision-driving claims in the applicable context. Shared source lineage is not counted as independent corroboration. Direct, indirect and status-quo alternatives are considered, with reasoned exclusions. Material contradictions and unknowns remain visible. Challenge the shortlist with a plausible counterexample and state what evidence could change it. Verify that the search record supports the stopping claim.
- **Optimized**: compare adequate reuse and the current process before adding a component. Criteria and commercial/operating fit trace to the scoped needs. Use comparable workloads and cost assumptions. Research effort targets uncertainties that could change the decision. Keep only benchmarks the decision uses.

### 4 Solution domain
- **Well written**: contexts, aggregates, invariants, commands and policies with IDs and a trace to R# and AS#; who may issue each command.
- **Correct**: every invariant holds under concurrency, failure, redelivery and clock skew (walk the material event orders in a decision table; add an executable interleaving check when the transition semantics are sufficiently specified and a table cannot settle the disputed outcome); the model covers every R#; no policy contradicts another.
- **Optimized**: each stateful piece is questioned: does the requirement really need stored state, or does a deterministic computation (hash, rule) give the same guarantee? Where can the state live at lower cost (in a system that already exists, in the event itself)? Then the smallest model that meets every R# (fewer contexts, aggregates, commands and states); no orphan element; the simplest consistency mechanism that suffices (conditional write before transaction, transaction before lock); placement with fewer hops and fewer ownership changes.

### 5 HLA
- **Well written**: "We will" ADRs with the strongest alternative and negative consequences; a diagram of what passes and what does not; cost 1-3-1 with price and volume sources.
- **Correct**: platform limits and timeouts fit the whole chain (official documentation); alarms fire on the failure they claim to catch; cutover and bypass with no loss or duplication; the cost recomputed in a script matches the table; ADRs do not contradict each other.
- **Optimized**: each technology compared with at least one real alternative and with the option of not having the piece (another database, another runtime, a service the team already operates, no new component), with cost, latency and operation measured; minimum cost today and at target, with the crossover point and what would change the choice; fewer pieces to operate (managed service before server, a component the team already operates before a new one); latency per hop within budget with measured headroom; reversible decisions where possible.

### 6 HLD
- **Well written**: every route with a full example; items with keys and fields; algorithms with written conditions (ALG#); failure modes with detection and recovery; a coverage table.
- **Correct**: write conditions are right (each ConditionExpression reviewed against the invariant); POCs with a negative control prove what they claim; error handling and redelivery are idempotent; no personal data in logs, traces or keys.
- **Optimized**: database reads and writes per message counted per path (and as few as possible); network calls in the synchronous path only where needed; cold start and package size measured; log and trace volume costed; configuration with the fewest keys.

### 7 Test plan
- **Well written**: each case Given / When / Then with the ID it proves; coverage matrix; environments, data and blockers with an owner; entry and exit criteria per environment and stage.
- **Correct**: each test would fail if the behavior were wrong (negative control executed or manual mutation); covers every AC, QS, invariant, failure mode, alarm and stage criterion; the environments and data exist or the blocker is named; no test touches a real production API.
- **Optimized**: each risk tested at the cheapest level that catches it (pyramid: unit and property before integration, integration before production); no duplicate case; suite time measured; each stage's sample at the minimum that gives the decision; what runs in CI on every PR separated from what runs before each stage.

## How to run with several agents

The advisors below form the stage council. Its size, its models and the spread across providers come from `scripts/council_size.py`; majority counting and the re-check are in [council](council.md). At a small tier, merge lenses into fewer advisors instead of dropping a gate.

- Well written: one mid-tier advisor applies the `artifact-routing` writing rules and `preserve.py`; another agent, with no context, answers the stage checklist (questions a cold reader must answer) from the document alone.
- Correct: one top-tier advisor per area with `correctness-brief.md` (algorithms and concurrency; architecture, limits and cost; requirements against the as-is; evidence and POCs) and one advisor from another provider or harness with the same scope, without seeing the other findings.
- Optimized: one top-tier advisor with the question "what can be removed, merged, moved to another technology or made cheaper while keeping every R#, AC and invariant", starting with the question most expensive to get wrong: does this piece need to exist? With a measurement script (cost per line, DynamoDB calls and capacity units per path, hops and latency, test suite time).
- The three run in parallel; the findings are merged into one table; fixes per stage; a new round only on the areas touched.

## Standalone stage review procedure

1. Freeze the candidate and its source decisions. Declare review budget and stop rule. Give independent readers the same candidate before exposing other findings. Ask one reader to reconstruct a real decision and one to break a claimed guarantee. Assign a simplification challenge to a reviewer: remove a boundary and identify the first observable loss, or recommend its removal.
2. Require a reproducible finding: source location, minimal scenario, promised outcome, possible actual outcome and smallest repair. Separate a model contradiction from a missing owner decision or an implementation experiment. Critical claims may need both a domain-side and an external-authority perspective.
3. The author deduplicates findings, repairs the candidate and records each disposition. An independent reviewer examines the revised text against the failed scenarios, plus a fresh variation. Record the exact revision, reviewer and lens, outcomes by severity, remaining limits and stopping reason. If a reviewer is unavailable, label its gate unverified. A self-check, model consensus or a trace entry is insufficient evidence of runtime behavior.
4. Scale evidence to the stage. Before architecture, compare the smallest adequate domain alternatives using concrete cases and state what measurement would change placement. Record unavailable operating data honestly. Follow the pass and nonconvergence rules above; do not expand an unresolved business decision into extra design.
