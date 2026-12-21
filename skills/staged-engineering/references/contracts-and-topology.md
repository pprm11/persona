# The two outputs every stage must have: contracts and decoupled topology

Every stage of a series delivers two things, whatever else it holds:

1. **Well-defined contracts** at every boundary.
2. **An infrastructure architecture that shows the topology and keeps the parts decoupled.**

The rest of each template is replaceable. Merge, rename, shorten or drop a section when a cheaper form answers the same question, and swap any technology. These two cannot be dropped, waived as "out of scope" or postponed to a later stage without an L# (accepted limit) with an owner. A stage page that lacks them fails `scripts/check_page.py --stage <stage>`.

The reason is the failure they prevent. Designs that read well still break in production at the seams. Typical breaks are a send whose result is unknown, a retry that duplicates an effect, a call with no timeout, a caller nobody authenticated, and two services that share a table and cannot ship apart. Each one is an undefined contract or a hidden coupling.

## Boundaries

A **boundary** is any place where one owner's code or data meets another's. It can sit between bounded contexts, between services, between a service and a job or scheduler, or between the system and an external system (a provider, a channel, a partner API, a human queue). Each boundary gets one contract card. A boundary without an owner on each side is itself a finding.

## The contract card

For every boundary, the stage defines (or, before its stage, marks as A#, Q# or P# with an owner):

| Field | What it says |
|---|---|
| Operation | The command, query or event, in the team's words, with its direction (who calls or publishes, who receives) |
| Inputs and outputs | Each field with its type, unit, range and whether it is required; the result for success |
| Preconditions | What must hold before the call, and who checks it |
| Postconditions | What holds after success, including what is persisted and what is observable outside |
| Errors | Domain errors (the business said no: the caller decides) apart from system errors (something failed: retry or escalate), each with a stable identity and the caller's action |
| Idempotency | Whether a repeat is safe, the idempotency key, who generates it, how long the receiver remembers it, and what a repeat returns |
| Timeout | The caller's deadline, and how it fits the budget of the whole chain |
| Retry and backoff | Who retries (one layer only), the attempt limit, bounded exponential backoff with jitter, what is never retried |
| Ordering and delivery | Ordering scope (per key, per partition, none) and the delivery semantics: at-most-once, at-least-once, or effectively-once (at-least-once delivery plus an idempotent receiver) |
| Unknown result | What happens when the caller cannot know whether the effect happened (timeout after send, crash before acknowledgement): how the state is resolved, by whom, and what the user sees meanwhile |
| Authentication and authorization | Who may call, how the caller proves it at the boundary, and what is checked on each request |
| Versioning and compatibility | Version scheme, which changes are compatible (additive fields, tolerant reader), how old and new run together, deprecation rule |
| Owner | The team that owns the contract and approves a change to it; the consumers it knows about |
| Quality attributes | Latency, throughput, availability and data freshness promised at this boundary, each with a number and source or a P# |
| Test | How it is proved: a consumer-driven contract test for each consumer, plus the failure cases (timeout, duplicate, out-of-order, unknown result) |

### What each stage adds

| Stage | Contracts it delivers |
|---|---|
| 1 Problem domain | Names every boundary in business words (who hands what to whom) and the **promise** each side makes: what must be true after the hand-off, what must never happen twice, how fast, and who answers when it fails. No technology, no schema |
| 2 As-is | The contracts as they actually behave today, per boundary: observed timeout, retry, idempotency, ordering and auth, each with proof or NOT VERIFIED; the gaps between the promise of stage 1 and today |
| 3 Market study | For each alternative family, which contract fields it gives (delivery semantics, idempotency, status query for an unknown result, versioning policy) and which the series would have to build |
| 4 Solution domain | **Domain contracts and events**: each command and event between contexts with inputs and outputs in domain types, preconditions, postconditions, domain errors, the idempotency key in domain terms, ordering needs and the owner context |
| 5 HLA | **Service and integration contracts**: the protocol and style of each boundary, delivery semantics, timeout, retry and backoff, versioning, auth at the boundary, the owner, the contract test, and the quality attributes on each boundary |
| 6 HLD | **Exact contracts**: schemas (request, response, event, error), the state machine of each stateful exchange, and the failure handling of each call, including the unknown result, with the test for each failure case |

## Topology and coupling

Every HLA and HLD (and the as-is, for what exists today) has a section titled "Topology and coupling" (or two sections, one per word) that shows:

- **Deployment and runtime topology**: services, data stores, queues and topics, schedulers and jobs, and external systems, with where each runs and per environment.
- **Data ownership**: which side owns each datum (one writer), who may read it and through which contract. A table read by two owners is a shared-data coupling and must be named.
- **Coupling per pair**: for each pair of parts that interact, a row with: sync or async; shared data or not; temporal coupling (must both be up at the same time?); the contract it uses; the connascence it carries (name, type, meaning, timing, value).
- **Replace and scale alone**: how each part can be replaced, deployed or scaled without changing the others, and the part that cannot (with the reason and an L# or a K#).

### Decoupling check

For each component, answer two questions in a table:

| Component | If it is replaced, what breaks? | How many other components change? |
|---|---|---|

A good answer is "only its adapter" and "zero". A component whose replacement changes several others marks a coupling that is either justified (with the reason, in an ADR) or a design finding. Use the integration strength, distance and volatility balance from *Balancing Coupling in Software Design* (Vlad Khononov, Addison-Wesley, 2024) to judge it: strong integration is acceptable at short distance or for parts that rarely change; strong integration across a long distance with volatile parts is the coupling to remove.

## Patterns to use, with sources

Use the established name and cite the source when a design relies on one:

| Pattern | Use it for | Source |
|---|---|---|
| Ports and adapters (hexagonal architecture) | Keep the domain independent of each technology, so an adapter can be replaced alone | Alistair Cockburn, [Hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/) |
| Transactional outbox | Change state and publish an event without a distributed transaction or a lost event | Chris Richardson, [Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html) |
| Idempotent receiver | Make at-least-once delivery effectively-once by remembering processed keys | Gregor Hohpe and Bobby Woolf, [Idempotent Receiver](https://www.enterpriseintegrationpatterns.com/patterns/messaging/IdempotentReceiver.html) |
| Anti-corruption layer | Translate an external or legacy model at the boundary so it does not leak in | Eric Evans, *Domain-Driven Design* (2003); [Anti-corruption Layer pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer) |
| Bulkhead | Isolate resources per dependency or tenant so one failure does not drain the rest | Michael Nygard, *Release It!* (2nd ed., 2018); [Bulkhead pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead) |
| Circuit breaker | Stop calling a failing dependency and fail fast with a defined fallback | Martin Fowler, [CircuitBreaker](https://martinfowler.com/bliki/CircuitBreaker.html) |
| Timeouts, retries and backoff with jitter | Bound waits and spread retries so they do not amplify an outage | Marc Brooker, [Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) |
| Idempotent APIs | Make a retried request safe and resolve an unknown result with the same key | Malcolm Featonby, [Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) |
| Consumer-driven contracts | Prove each consumer's expectations against the provider before release | Ian Robinson, [Consumer-Driven Contracts](https://martinfowler.com/articles/consumerDrivenContracts.html); [Pact](https://docs.pact.io/) |
| Design by contract | Preconditions, postconditions and invariants as the terms of an operation | Bertrand Meyer, *Object-Oriented Software Construction* (2nd ed., 1997) |
| Connascence | Name the kind and strength of coupling between two parts | Meilir Page-Jones, *What Every Programmer Should Know About Object-Oriented Design* (1995); [connascence.io](https://connascence.io/) |
| Coupling balance | Judge coupling by integration strength, distance and volatility together | Vlad Khononov, *Balancing Coupling in Software Design* (2024) |

## Reviewer checks (yes or no)

Every stage review answers these along with the stage's own checks. A "no" is a blocking finding unless an L# with an owner accepts it.

| # | Check |
|---|---|
| CT-1 | Every boundary of the stage's scope is listed, with an owner on each side |
| CT-2 | Every boundary has a contract card with the fields this stage must deliver (table above); a field not yet decidable is an A#, Q# or P# with an owner |
| CT-3 | Domain errors are apart from system errors, and each error names the caller's action |
| CT-4 | Every effect that can be repeated has an idempotency key, and the delivery semantics are stated (at-most-once, at-least-once or effectively-once) |
| CT-5 | Every remote call has a timeout that fits the chain budget, and exactly one layer retries, with bounded backoff and jitter |
| CT-6 | (HLD, and HLA where an effect is external) The unknown result has a defined resolution and a test |
| CT-7 | Every boundary states how the caller is authenticated and authorized |
| CT-8 | Every contract states its versioning and how old and new versions run together |
| CT-9 | Every contract has a test: consumer-driven for each consumer, plus the failure cases |
| TC-1 | (As-is, HLA, HLD) The topology shows every service, data store, queue, scheduler and external system, per environment |
| TC-2 | Every datum has one owning writer; shared data between owners is named as a coupling |
| TC-3 | Every interacting pair has a coupling row: sync or async, shared data, temporal coupling, contract |
| TC-4 | The decoupling check lists each component, what breaks if it is replaced and how many others change, and each high count is justified by an ADR or raised as a finding |
| TC-5 | Each part can be scaled and deployed alone, or the exception is an L# or K# with an owner |

## Lexical check

`scripts/check_page.py --stage <problem-domain|as-is|market-study|solution-domain|hla|hld>` fails when the page lacks a heading with "contract"; for the as-is, HLA and HLD, when it lacks a heading with "topology" and one with "coupling"; for the solution domain, HLA and HLD, when the contracts section does not mention the fields that stage must define; and for the HLA and HLD, when the topology and coupling section does not mention sync or async, shared data, temporal coupling, replacement and scaling. For another delivery language, extend the heading and field words with the terms file. The check sees words, not meaning: the reviewer still answers CT-1 to CT-9 and TC-1 to TC-5.
