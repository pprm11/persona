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

C4 shows what exists and how it connects. It does not show who decides, what is enforced where, what is trusted, or what fails together. Add the views that answer those questions for this system, each as a drawn diagram with a title, legend and labeled arrows:

- **Control plane and data plane**: which components decide and configure, which carry the work, and which flows cross between them.
- **Decision and enforcement points**: where each rule is evaluated and where its outcome is enforced; a decision with several enforcement points, or an enforcement without a decision, is a finding.
- **Trust boundaries and data flow**: where data of each sensitivity moves, where identity is checked, where a boundary is crossed.
- **Failure domains and degradation**: what fails together, what the system does when each dependency is down (fail open, fail closed or fallback), and the ceiling of each timeout along the chain.
- **Dependency direction**: layers or ports and adapters, with the rule that points inward and the test that enforces it.
- **Deployment per environment** and, when the system moves state, **consistency and ownership of data**: who writes each piece of state and in which transaction.
- **Evolution**: how the structure changes (extension points, versioned contracts, migration path).

Pick the ones that matter to the quality objectives. A view that nothing in the quality objectives asks for is cut. Each view says which objective or concern it answers.

## Rules of the reader edition

The HLA shows the chosen structure and the ADRs. No SQL, no function signatures, no lock order (these are HLD). ADRs show options considered as engineering options, with the strongest alternative and why it loses on the objectives. They do not show how the team voted.

## Reviewer checks (yes or no)

| # | Check |
|---|---|
| HA-1 | 3 to 5 quality objectives, each a six-part scenario with a measure and a number |
| HA-2 | Each objective links to a strategy row, to a verification and to a sub-objective of stage 1 |
| HA-3 | A stakeholder table lists concerns, and each view says which it answers |
| HA-4 | The context diagram shows only the system, people and directly connected systems, without technology |
| HA-5 | Every diagram has a title, a legend and labeled arrows |
| HA-6 | Each container has a technology; each arrow has an intent and a protocol |
| HA-7 | No diagram mixes levels; each block has a one-sentence responsibility |
| HA-8 | At least two runtime views exist, and one is a failure |
| HA-9 | A deployment view exists per environment |
| HA-10 | Decision and enforcement points are shown, and each rule has one decision point |
| HA-11 | Control plane and data plane are separated when the system has both |
| HA-12 | Trust boundaries and failure domains are drawn, with the behavior on each dependency failure |
| HA-13 | Each expensive or risky decision has an ADR with status, two real options, the reason for rejection, negative consequences and a confirmation |
| HA-14 | Each risk and each debt has a mitigation and an owner |
| HA-15 | The HLA has no SQL, function signature, lock order or pseudocode |

## Done when

Each ADR says "We will ...", has the strongest alternative and why it loses, and the negative consequence; routine decisions sit in the decisions file and have no ADR; the cost has a price source and a volume source; the traffic diagram covers everything that passes and everything that does not.
