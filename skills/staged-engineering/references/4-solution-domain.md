# Stage 4: solution domain (RFC)

Reader: an engineer who checks the domain model before the architecture. Still no technology: contexts, aggregates, invariants, commands, policies and where the piece sits (placement).

## Skeleton

```
# RFC: <topic>, solution domain
Series: ...
## In one minute · ## Conventions
## From subdomains to bounded contexts   one context per subdomain, or the reason for merging. A canvas per context: purpose in business words, class, role, inbound and outbound messages, language, business decisions, assumptions, verification metric
## Context map              DIAGRAM: each relation with its DDD pattern and its coupling (shared model or translated, sync or async need) (anticorruption layer, conformist, customer-supplier, open host service, published language, partnership, shared kernel, separate ways) and its direction; the map says which question it answers
## Language of each context   a term in two contexts has its translation written
## Ownership by context     matrix: context × data it owns × who may write
## Aggregates               one subsection each: purpose, fields, invariants I#, lifecycle
## State diagrams          DIAGRAM per stateful aggregate: states, transitions with event and condition, final states; no combination of flags the business forbids
## Message flows           DIAGRAM per main scenario: numbered commands, events and queries between contexts (5 to 9), with the data and the time words
## Workflows               entry, success exit, error exit, side effects
## Commands and domain events   command → aggregate → events; who may issue it. No command or event is named after a table or a create/update verb
## Domain contracts and events   per command and event that crosses a context: inputs and outputs in domain types, preconditions, postconditions, domain errors apart from system errors, the idempotency key in domain terms, ordering needs, the owner context ([contracts-and-topology](contracts-and-topology.md))
## Decision model          when the core domain is a decision: decision requirements diagram, decision tables with hit policy, named specifications (rule-anatomy.md)
## Policies                 e.g. expiration, disputed authority, conflicting changes: each as WHEN/IF ... THEN
## Measurement              exposure log, comparison report, who builds it
## Where each rule lives   each rule, invariant and requirement of stage 1 in exactly one place; the table is built from the spine (spine.md)
## Placement of the piece    boundary placement only, in domain words. A technology or a mechanism choice goes to the HLA as an ADR
## Prior art (summary)      3 lines + link to the market study
## Assumptions · ## Open questions · ## Next steps
```

## How to do it

1. Trace: each BR# and R# from stage 1 and each AS# from the as-is → an aggregate, invariant, command or policy. A requirement with no home is a hole; an element with no requirement is an orphan (remove it or justify it).
2. Testable invariants: each I# later becomes a test or a write condition in the HLD (e.g. "first write wins", "a closed item never reopens").
3. Neutral placement options when others decide. When a decision is made, state the rule or fact only and move the options to Background. Record the owner, date and effect in `decisions-rN.md` in the working layer. Keep a dated "as of" only next to a measured number or a time-limited fact.
4. Explicit concurrency policy: what happens when two events arrive together (close × new event, late status × newer one).

## Rules of the reader edition

This stage shows the model, not how it was chosen. No benchmark tables, no "what the benchmark says", no rejected candidates from the process. Use the glossary of stage 1; do not introduce a second vocabulary. A rule or ID is named for the reader, with the ID only as a secondary anchor if the user allows it.

## Reviewer checks (yes or no)

| # | Check |
|---|---|
| DS-1 | Each context has a canvas with a purpose in business words |
| DS-2 | The context map is a diagram, answers a stated question and names the pattern and direction of every relation |
| DS-3 | Each main scenario has a message-flow diagram |
| DS-4 | Each stateful aggregate has a state diagram with conditions and final states |
| DS-5 | Each rule lives in exactly one context, aggregate or policy |
| DS-6 | Each aggregate lists its invariants, the consistency boundary, and references others only by ID |
| DS-7 | Each invariant has a way to be verified |
| DS-8 | Every sub-objective, rule and requirement of stage 1 has a place, or is out of scope with a reason |
| DS-9 | No command, event or term is named after a table or a create/update verb |
| DS-10 | When the core domain is a decision, the decision model shows the hit policy and the duties apart from the outcome |
| DS-11 | Every command and event between contexts has a domain contract: types, preconditions, postconditions, domain errors, idempotency key, ordering and owner |

## Done when

Every R# has a model element, every command says who may issue it, every invariant has a way to be verified, and every message between contexts has a domain contract.

## Adversarial walkthrough for consequential actions

Pick a routine case and a counterexample that crosses an ownership boundary. For each consequential command identify the authorized actor, scope, source of truth, preconditions, externally observable effect and who resolves uncertainty. Work through a conflicting update or replay in both orders, including a lost acknowledgement. Distinguish what the model can prevent locally from what a collaborator must guarantee. Where the collaborator lacks that capability, specify degraded behavior and residual risk.

Stress any proposed shared abstraction against materially different scoped workflows, including one where it should be absent. For each retained boundary explain what a simpler placement would lose. Trace the original failing case to the revised invariant and record the independent retest in the stage review receipt. Keep unsettled operating responsibility and unmeasured results explicit.
