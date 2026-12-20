# Rules, invariants, policies and decisions across the stages

Use this when the problem is governed by business rules, and above all when the core domain is a decision (route, approve, escalate, price). The same rule is described four times, at four levels, and never decided twice.

## Five things that look alike

| Thing | What it is | Source of the idea |
|---|---|---|
| Rule | A business criterion its owner can change. Structural (terms and facts) or behavioral (an obligation or a prohibition). It holds no action | Ross, Business Rules Manifesto |
| Invariant | A state that must stay consistent inside an aggregate boundary. A violation is a defect, not a decision | Vernon |
| Policy | A reaction: "whenever X happens, do Y". It orchestrates the decision and its effect | EventStorming |
| Decision | The single output for the facts of one moment: outcome, winning rule, evidence, duties | DMN |
| Specification | A named predicate that composes with and, or, not | Evans and Fowler |

## Anatomy of a rule

| Field | Purpose |
|---|---|
| Stable ID and short name | Trace and explanation of an outcome; the name is the reader's label |
| Statement | One declarative sentence, no action inside |
| Type | Structural or behavioral; prohibition, transfer, permanence or its domain equivalents |
| Source | The owner who defined it, and when. A rule without an owner's source is doubtful: list it for the owner instead of treating it as true. Existing documentation, knowledge bases and code are claims until an owner confirms them |
| Trigger and inputs | The facts the rule reads, with closed values |
| Condition | One row of a decision table, or a composed specification |
| Outcome | One value from a closed list, never free text |
| Precedence | Explicit; never by the order of rows |
| Exceptions | Written as other rules |
| Examples and near misses | Given, when, then. An example nobody can resolve is a question, not a rule |
| Owner, version, validity | Who approves a change, and the version needed to replay an old decision |
| Sub-objective served | The spine item it serves ([spine](spine.md)) |
| Tests | Each rule has at least one case; a case citing an unknown rule fails |

When rules are removed because they have no valid source, list every removed rule and changed behavior for the owners, so nothing is lost by accident.

## Where each part lives

| Part | Stage |
|---|---|
| Statement, source, examples, near misses, invariants, order between prohibitions and permissions | Problem domain |
| Decision requirements diagram (DRD), decision tables with hit policy, named specifications, aggregates with states | Solution domain |
| Where the decision runs, the decision point and the enforcement points, how the decision record joins the transaction, the ADR on the mechanism | HLA |
| Table types, evaluation pseudocode, decision-record schema, completeness test, shadow run of a new version | HLD |

## Mechanism

- **Decision table** when inputs are finite and the outcome is one value. Use a hit policy from DMN: Unique (overlap is an error), Any (overlap only if outputs agree), Priority (overlap allowed, the highest-priority output wins), Collect (all outputs). Avoid First: the logic then depends on row order.
- **Duties that must never be lost** (always notify, always record) sit in a separate decision with Collect, so a winning rule cannot hide them.
- **Specifications** name the predicates inside cells; each gets a test. They do not settle precedence.
- **A policy chain** only when the order is itself business meaning ("safety before sales").
- **A general rules engine** rarely: it decides execution order and makes chaining hard to follow (Fowler, RulesEngine).
- **A language model gives signals, code decides**: the model fills structured fields with evidence; the table in code decides the outcome. A regular expression over free text is not a guard.

## Make the decision traceable and testable

- **Decision record**: decision ID, hashed subject, inputs with evidence, all matching rules and the winner, rule-set version, output, requester. Mask sensitive fields before storing (OPA decision logs).
- **Completeness and overlap**: with closed input values, a test enumerates the combinations and fails on one without a rule or with an accidental overlap.
- **Rule change**: the new version runs in shadow, recording its answer next to the live one, and recorded inputs can be replayed before it decides.
