# Stage 4: solution domain (RFC)

Reader: an engineer who checks the domain model before the architecture. Still no technology: contexts, aggregates, invariants, commands, policies and where the piece sits (placement).

## Skeleton

```
# RFC: <topic>, solution domain
Series: ...
## In one minute · ## What changed in revision N · ## Conventions
## From subdomains to bounded contexts   one context per subdomain, or the reason for merging
## Context map              upstream/downstream, conformist, anticorruption layer; who calls whom
## Ownership by context     matrix: context × data it owns × who may write
## Aggregates               one subsection each: purpose, fields, invariants I#, lifecycle
### Removed aggregates      "Removed in revision N: <reason>"
## Commands and domain events   command → aggregate → events; who may issue it (e.g. the participant, policy owner or fulfillment authority)
## Policies                 e.g. expiration, disputed authority, conflicting changes: each as WHEN/IF ... THEN
## Measurement              exposure log, comparison report, who builds it
## Decision: placement (ADR-# or D#)   options A to E with pros and cons; the decision and why; Background: the options compared
## Prior art (summary)      3 lines + link to the market study
## Assumptions · ## Open questions · ## Next steps
```

## How to do it

1. Trace: each BR# and R# from stage 1 and each AS# from the as-is → an aggregate, invariant, command or policy. A requirement with no home is a hole; an element with no requirement is an orphan (remove it or justify it).
2. Testable invariants: each I# later becomes a test or a write condition in the HLD (e.g. "first write wins", "a closed item never reopens").
3. Neutral placement options when others decide. With a team decision, record "Team decision, date" and move the options to Background.
4. Explicit concurrency policy: what happens when two events arrive together (close × new event, late status × newer one).

## Done when

Every R# has a model element, every command says who may issue it, and every invariant has a way to be verified.

## Adversarial walkthrough for consequential actions

Pick a routine case and a counterexample that crosses an ownership boundary. For each consequential command identify the authorized actor, scope, source of truth, preconditions, externally observable effect and who resolves uncertainty. Work through a conflicting update or replay in both orders, including a lost acknowledgement. Distinguish what the model can prevent locally from what a collaborator must guarantee. Where the collaborator lacks that capability, specify degraded behavior and residual risk.

Stress any proposed shared abstraction against materially different scoped workflows, including one where it should be absent. For each retained boundary explain what a simpler placement would lose. Trace the original failing case to the revised invariant and record the independent retest in the stage review receipt. Keep unsettled operating responsibility and unmeasured results explicit.
