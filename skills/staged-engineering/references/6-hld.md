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
## Interfaces               routes with method, path, auth, full request and response, errors with the caller's action
## Data                     the table, every item with keys and fields, retention/TTL, IAM least privilege
## State diagram          DIAGRAM: each state of the main entity, transitions with trigger and condition, final states and one-way transitions
## Data model              DIAGRAM: entities, keys, who writes each, invariants, retention
## Decision tables        when there are rules: inputs, output, hit policy, the default rule; the decision-record schema; the completeness test
## Algorithms               one subsection each, id ALG# (A# is reserved for assumptions), pseudo-code in fenced blocks, conditions (e.g. DynamoDB ConditionExpression) written out
## Sequences                DIAGRAM: sequence per key scenario, with the error and timeout branches and where state is written
## Design alternatives      at least two real alternatives of the design, including doing nothing, and why they lose
## Failure modes            table: failure · detection · behaviour · recovery
## Configuration · ## Observability (log line, metrics, alarms, tracing, dashboard) · ## Security · ## Cost
## <Rollout>                stages, entry/exit criteria per stage (from BR#), kill switches, rollback
## Migration from the current state   steps by dependency, each with what blocks it (Q#)
## Tests                    unit, contract, load; what each proves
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
| HD-1 | The header has a state, owner and approvers |
| HD-2 | Goals, non-goals and the link to the HLA items covered exist |
| HD-3 | At least two real design alternatives are present, including doing nothing |
| HD-4 | Each main flow has a sequence diagram with the error and timeout branches |
| HD-5 | The main entity has a state diagram with conditions and final states |
| HD-6 | The data model shows who writes each entity, the invariants and the retention |
| HD-7 | Each interface has a full example of input, output and error, with the caller's action |
| HD-8 | Each algorithm has pseudocode with its conditions written |
| HD-9 | Each failure mode has detection, chosen behavior and recovery |
| HD-10 | A metric or event shows it works in production, with a limit and an alarm |
| HD-11 | A rollout and rollback plan exists, with versions running together and state in flight |
| HD-12 | The coverage table links every requirement, acceptance check and invariant to a part of the HLD and a test |

## Done when

The coverage table links every R#, AC# and I# to a part of the HLD and to a test or POC; every route has a full example; every failure mode has detection and recovery.
