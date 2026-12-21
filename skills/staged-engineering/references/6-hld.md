# Stage 6: high level design (HLD) and POCs

Reader: whoever will implement. Exact: routes, payloads, items, write conditions, algorithms and failures. Condition before action.

## Skeleton

```
# High level design (HLD): <system>
Series: ...
## In one minute            answer, the ask to implementers and reviewers, the numbers the POCs proved
## Header                  state, owner, approvers, the HLA items this HLD covers
## Goals and non-goals     a non-goal is something a reader could expect, not a negated goal
## Components             DIAGRAM: C4 component level of the module, the responsibility of each and the direction of dependency
## Contracts                per boundary: the exact schemas (request, response, event, error), the state machine of each stateful exchange, the idempotency key and its retention, timeout, retry and backoff, delivery semantics, versioning, owner, the consumer-driven contract test, and the failure handling of each call, including an unknown result ([contracts-and-topology](contracts-and-topology.md))
## Interfaces               routes with method, path, auth, full request and response, errors with the caller's action
## Topology and coupling    the HLA topology refined to components: where each runs, who owns each datum, coupling per pair, how each is replaced or scaled alone, and the decoupling check with the final counts
## Data                     the table, every item with keys and fields, retention/TTL, IAM least privilege
## State diagram          DIAGRAM: each state of the main entity, transitions with trigger and condition, final states and one-way transitions
## Data model              DIAGRAM: entities, keys, who writes each, invariants, retention
## Decision tables        when there are rules: inputs, output, hit policy, the default rule; the decision-record schema; the completeness test
## Algorithms               one subsection each, id ALG# (A# is reserved for assumptions), pseudo-code in fenced blocks, conditions (e.g. DynamoDB ConditionExpression) written out
## Sequences                DIAGRAM: sequence per key scenario, with the error and timeout branches and where state is written
## Design alternatives      at least two real alternatives of the design, including doing nothing, and why they lose
## Failure modes            table: failure · effect · severity · cause · occurrence · priority · owner · detection · behaviour · recovery
## Retry policy             attempt limits, bounded exponential backoff, jitter and retry throttling
## Configuration · ## Observability (log line, metrics, alarms, tracing, dashboard) · ## Security · ## Cost
## <Rollout>                stages, entry/exit criteria per stage (from BR#), kill switches, rollback
## Migration from the current state   steps by dependency, each with what blocks it (Q#)
## Tests                    unit, contract, load; what each proves; deterministic concurrency simulation with injected network, disk and time failures where guarantees depend on event ordering
## Coverage                 table: R# / AC# / I# → where in this HLD → which test
## Technology choices       libraries and tools only; structural technology was decided in the HLA, and one of the two documents is the source for each choice
## Proof of concept results one subsection per POC + "What the proofs of concept leave open"
## Drawbacks, open questions and future possibilities
```

## POCs

- A POC proves a concept, not a feature: write the hypothesis and the pass criterion before running. The criterion must be able to fail: run a negative control that breaks without the protection under test (no shared lock in the harness, no result built to pass) and a load that can exceed the limit the POC claims to prove. Without the mock tool (moto, a local database), use a stand-in and say which one and what it does not prove. A POC with several checks has one control per check, and the summary says how many checks have a control. Synthetic data follows the HLD formats (key, id, log line); with another format the POC proves something else.
- Local, no cloud: mocks (moto for DynamoDB, respx for HTTP, k6 for load), synthetic data, no real phone numbers. moto proves the shape of the call, not atomicity: concurrent conditional writes go to DynamoDB Local, or to a local database declared as a stand-in.
- Cap of 5 minutes per POC; if it exceeds that, reduce the load and say by how much.
- Result with a measured number, the command to reproduce it and what stayed open. Examples: stable draw across stages (chi-square), first write wins with 40 threads, added p95 latency without a database, a close × new event race.
- A POC finding that changes the design goes back to the right stage (invariant in stage 4, ADR in stage 5) and enters the cascade.

## Rules of the reader edition

The HLD is not an implementation manual: it shows the trade-offs, not only the steps. The release plan is its own short document, linked from here, when the plan is more than a few lines. No process narrative, no candidate that lost the process.

## Reviewer checks (yes or no)

| # | Check |
|---|---|
| HD-1 | Does the header state the status, owner and approvers, with goals, non-goals and links to the HLA and covered IDs? |
| HD-2 | Does each module identify the decision it hides, its layer and dependency direction? |
| HD-3 | Does each interface have preconditions, postconditions, errors with stable identities, caller actions and a complete example? |
| HD-4 | Does each schema or contract change state its compatibility and work with the previous version running alongside it? |
| HD-5 | Is each HLA invariant expressed as a database constraint or write condition, with a test? |
| HD-6 | Does the main entity have a state diagram with conditions, final states, irreversible transitions and behavior when nobody responds? |
| HD-7 | Does each decision have pseudocode or a table with hit policy, explicit precedence and a default rule? |
| HD-8 | Are lock order, behavior with two instances and the idempotency key for each effect specified where applicable? |
| HD-9 | Does each remote call have a timeout, error classification and a single retrying layer? |
| HD-10 | Does each main flow have a sequence with error and timeout branches? |
| HD-11 | Does each component have failure modes with detection, action and owner? |
| HD-12 | Does each alarm have a threshold, named owner and runbook? |
| HD-13 | Are there property-based or state-based tests for decisions and the state machine, and a contract test at each boundary with another team? |
| HD-14 | Does the coverage table link every requirement, acceptance criterion and invariant to an HLD section and a test? |
| HD-15 | Does the rollout cover enabling, disabling, the metric that triggers rollback and versions running together? |
| HD-16 | Are there at least two real alternatives, including doing nothing, with reasons for rejection and drawbacks? |
| HD-17 | Does every boundary have an exact schema, a state machine where the exchange has state, and failure handling for timeout, duplicate, out-of-order and unknown result, each with a test? |
| HD-18 | Does the topology and coupling section pass TC-1 to TC-5, with the decoupling check at component level? |

## Done when

Every boundary has an exact contract with its failure handling, including the unknown result. The coverage table links every R#, AC# and I# to a part of the HLD and to a test or POC; every route has a full example; every failure mode has detection and recovery.
