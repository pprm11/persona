# Stage 5: high level architecture (HLA) with ADRs

Reader: the platform reviewer who approves the architecture. arc42 + C4 structure, lean.

## Skeleton

```
# High level architecture (HLA): <system>
Series: ...
## In one minute            decision, ask to reviewers (approve the architecture and ADRs), key numbers, open items
## Goals and quality objectives   3 to 5 objectives, each a six-part scenario (source, stimulus, artifact, environment, response, measure) tied to the sub-objectives of stage 1, with its fitness function (a test, metric or alarm)
## Stakeholders and concerns   table: who, what they care about, which view answers it
## Constraints             cite AS# and team decisions
## Context and scope        C4 context diagram: the system, people and directly connected systems; no technology
## Traffic through the <component>   every webhook, event and destination that passes AND that does not pass, diagram + table
## Solution strategy      table: quality objective → approach → where the detail is
## Building blocks (C4 containers)   technology in each box, intent and protocol on each arrow, one sentence of responsibility per block
## Beyond C4: the views that carry the argument   see "Views beyond C4" below
## Contracts at each boundary   one card per service, job and external-system boundary: protocol and style, delivery semantics, idempotency key, timeout, retry and backoff, auth at the boundary, versioning, owner, contract test, and the quality attributes promised there ([contracts-and-topology](contracts-and-topology.md))
## Topology and coupling    deployment and runtime topology (services, data stores, queues, schedulers, external systems); who owns each datum; a coupling row per pair (sync or async, shared data, temporal coupling, connascence); how each part is replaced or scaled alone; the decoupling check
## Runtime views            one subsection per scenario: happy path, reverse events, kills, outage, bypass, scheduled sends...
## Deployment               per environment (dev / test / prod)
## Cross-cutting concepts · ## Observability and monitoring   logs (no PII, retention), metrics, alarms → destination, dashboard, tracing
## Cost and hosting decision   1-3-1: one problem, three options, one recommendation; price list with date; volume basis with source; crossover
### Public benchmarks (summary)   3 rows + link to the market study
## Technology choices (summary, apply the ADR test; the HLD does not repeat it)   language, runtime, IaC, test tools: options, criteria, decision; detail in the HLD; a consequential decision becomes an ADR, a routine one goes to the decisions file (see ADR or decisions file)
## Decisions to record as ADRs     only those that pass the ADR test below; table ADR-#: "We will ..." · basis · alternatives and why they lose · negative consequences
## Quality scenarios · ## Risks and technical debt (K#) · ## Assumptions added · ## Open questions · ## Future possibilities
```

## Cost 1-3-1

1. Public provider price per region (e.g. `curl` the AWS price list JSON and keep the file with its date). No prices from memory.
2. Volume today and at target, with a source (business data, a capacity file at a commit). Derived units stated explicitly (e.g. requests per user per day × downstream calls per request).
3. Three options with the cost per line (compute, requests, gateway, database, logs, metrics and alarms) today and at target, the crossover point and what would change the decision. Each line has a price or NOT PRICED with a ceiling and a Q#. The priced topology is the one in the Deployment section (number of tasks, load balancer, NAT, database, outbound traffic). Without a target volume from the owners, use 1×, 10× and 100× of today's volume. Cite the price list file and the SKU of each price. Use the first on-demand tier, no free tier, and say whether the target volume crosses a tier. The table totals come from the saved cost script, with no hand calculation. AWS price list codes: `AWSLambda`, `AmazonApiGateway`, `AmazonDynamoDB`, `AmazonCloudWatch`, `AmazonECS` (Fargate), `AWSELB`, `AmazonRDS`, `AmazonSQS`, `AmazonSNS`, `AWSSecretsManager`; NAT Gateway and outbound traffic live in `AmazonEC2` (large file: filter by `usagetype` with `NatGateway` and `DataTransfer-Out`).
4. Decide (when the user asks for a decision) and write the ADR.

## ADR or decisions file

Record an ADR for a consequential trade-off, for a decision the team or an external constraint requires, or when the rationale is worth keeping for the next reader. This covers product and design rules as well as technology. A routine choice (small, revertible, reusing what exists, rationale in one clause) gets one row in the decisions file (`decisions-rN.md`, format in `cross-cutting.md`) with its date, who can revert it and the linked open question. Three questions help tell the two apart: is it hard to reverse, would it surprise a reader without context, was it a real trade-off between alternatives? They guide the judgment and do not all have to hold. When an existing ADR already settles the choice, record it in the decisions file with a citation and keep an ADR only for the local trade-off around it.

## How to choose technology (goes into the Technology choices section)

Compare language, runtime, framework, libraries, IaC and test tools by stated criteria (cold start, maturity, what the team already uses, operating cost) and decide; the detail goes to the HLD; apply the ADR test above to decide whether the choice becomes an ADR or a log line.

## Views beyond C4

C4 is a starting point. Select views by stakeholder concern and quality objective; record why a view does not apply. Each view identifies the concerns it answers. Use diagrams or tables suited to the concern; diagrams have titles, legends and labeled arrows, and do not mix levels.

| View | Question it answers | When required |
|---|---|---|
| Context | What is in scope and which neighbors act on the same object? | Always |
| Containers and blocks | What runs, who is responsible and how do parts connect? | Always |
| Data, control and management planes | How does versioned configuration reach the work asynchronously with bounded delivery; how is the last-known configuration retained on control-plane failure and what if it is lost; what drives each plane's scaling? | When those responsibilities exist |
| Decision and enforcement | Who decides, supplies facts, administers policy and enforces outcomes? | When decisions govern actions |
| Runtime sequences | How do parts collaborate through failure and recovery? | Always |
| Concurrency and state | What runs concurrently, what serializes each decision, and what are the business states and events? Transitions belong in the HLD. | When concurrency or state matters |
| Data and ownership | Who writes, reads and retains each datum; what is authoritative; where are transaction boundaries; what consistency applies; and what is the sensitive-data lifecycle? | When data is owned or exchanged |
| Effects and delivery | What delivery guarantee applies and where are duplicates handled? | When external effects occur |
| Deployment | Where do blocks run and on which infrastructure? | Per relevant environment |
| Failure and recovery | What fails together, who detects and acts, and how does service recover? | When dependencies or failure domains matter |
| Observability and audit | How are objectives measured and the error-budget policy applied? How are audit and security records separated and tampering detected? | When operating or auditing the system |
| Security and privacy | Show a trust-boundary diagram and data classifications per storage; state the processing basis and who confirms retention under applicable requirements. | When trust boundaries or sensitive data exist |
| Operation and evolution | How are versions run together, backups restored, and changes migrated or rolled back? What criteria move a decision rule from observation to enforcement? | When deployment or evolution is in scope |
| Cost | What drives cost and changes the choice? | When cost affects the decision |
| Quality scenarios and tactics | How are measurable objectives achieved and verified? | Always |
| Decisions | Which alternatives and trade-offs explain the structure? | For consequential decisions |
| Risks, sensitivity and trade-offs | Name sensitivity points, trade-off points and non-risks with their assumptions; who mitigates each risk? | When risks or debt exist |
| Correspondence between views | Map blocks, planes, roles, ownership, deployment and scenarios across views. | When multiple views describe the system |

Show dependency direction and its enforcement when layers or ports and adapters matter; identify failure behavior and timeout budgets where dependencies cross boundaries. Link each objective to a strategy, verification and stage 1 sub-objective. Give each risk and debt an owner and mitigation.

## Rules of the reader edition

The HLA shows the chosen structure and the ADRs. No SQL, no function signatures, no lock order (these are HLD). ADRs show options considered as engineering options, with the strongest alternative and why it loses on the objectives. They do not show how the team voted.

## Reviewer checks (yes or no)

| # | Check |
|---|---|
| HA-1 | Are there 3 to 5 quality objectives in a utility tree, each leaf with a six-part scenario, numeric measure, named tactic and fitness function? |
| HA-2 | Does a stakeholder table list concerns, and does each view identify the concerns it answers? |
| HA-3 | Does the context show every neighbor acting on the same object, without technology? |
| HA-4 | Does each container have technology and responsibility, each arrow intent and protocol, and each diagram a title and legend? |
| HA-5 | Where applicable, are data, control and management planes defined, every part assigned, and configuration delivery and version shown? |
| HA-6 | Where applicable, does the view describe data-plane behavior on control-plane failure, with no recovery path depending on the control plane? |
| HA-7 | Is there one decision point or a reason for more; is each enforcement point listed with its decision request, obligations and fail-open or fail-closed behavior; are bypasses marked? |
| HA-8 | Are there 2 to 4 sequences, including failure and recovery? |
| HA-9 | Where applicable, does the concurrency view identify processes, instance counts and the resource serializing each decision? |
| HA-10 | Does each datum have one named writer, a source of truth, retention and a contract for cross-owner reads? |
| HA-11 | Does each external effect state its delivery guarantee, deduplication location and behavior on a mid-process crash? |
| HA-12 | Is there a deployment view per environment? |
| HA-13 | Does each failure mode have a blast radius, detection, an owner who acts and recovery, and is each dependency marked strong or weak? |
| HA-14 | Does each journey have an SLI and SLO, each decision a record of input, policy version and outcome, and the audit trail retention with a legal basis? |
| HA-15 | Does each consequential decision have an ADR with status, at least two real options, reasons for rejection, negative consequences and confirmation? |
| HA-16 | Is the HLA free of SQL, function signatures, lock order and pseudocode? |
| HA-17 | Does every boundary have a contract card that passes CT-1 to CT-9 of [contracts-and-topology](contracts-and-topology.md) at the HLA level? |
| HA-18 | Does the topology and coupling section pass TC-1 to TC-5, and does the decoupling check justify every component whose replacement changes others? |

## Done when

Every boundary has a service or integration contract with its quality attributes, and the decoupling check is complete. Each ADR says "We will ...", has the strongest alternative and why it loses, and the negative consequence; routine decisions sit in the decisions file and have no ADR; the cost has a price source and a volume source; the traffic diagram covers everything that passes and everything that does not.
