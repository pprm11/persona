# Stage 1: problem domain (RFC)

The problem domain is a page of its own. Reader: whoever decides whether the problem and the requirements are right (platform team, business owner). It never carries solution content: no model, prompt, table or benchmark of a candidate solution. Evaluation of a solution belongs to stages 3 to 5. This stage is the source of all the others. Preserve user-imposed business, ownership and delivery constraints, including an already chosen product or framework. Distinguish those binding choices from implementation technology still open for later stages.

## Skeleton (use the delivery language set for the series, keeping this order)

```
# RFC: <topic>, problem domain
Status · Date · Author · Decision owners
Series: 1 problem domain (this document) · 2 [as-is](...) · 3 [market study](...) · 4 [solution domain](...) · 5 [HLA](...) · 6 [HLD](...) · [README](...)

## In one minute            answer + ask + the 3 rules that matter + what is still open (with owner)
## Conventions              BCP 14 keywords (MUST/SHOULD/MAY), EARS (WHEN, WHILE, IF ... THEN), ID kinds
## Motivation               the unresolved need, who feels it, consequence of doing nothing
## Stakeholders and outcomes   buyer, user, beneficiary, operator and provider where distinct; needs, incentives and conflicts. Mark each need and conflict as evidenced, inferred or owner-decided; cite the source or say how to verify it
## Goal, sub-objectives and non-goals   G#, N#; goal as an outcome; a MECE split with an indicator (formula, baseline, target, "reached" rule) per sub-objective; proof with real cases (see spine.md)
## Assumptions              A#: working answers, each with what would change if wrong
## Context
### Current state           short; the detail lives in the as-is stage
### Decisions that shape the problem
State each rule or fact only. Record the owner, date and effect in `decisions-rN.md` in the working layer. Keep a dated "as of" only next to a measured number or a time-limited fact.
### <Flow around one unit of work>               e.g. traffic around one Conversation
## Domain vision          up to five sentences, no technical term
## Problem domain
### Domain story / event timeline   DIAGRAM: actors, work objects and business verbs, numbered; past-tense events, policies ("whenever X, then Y"), hot spots. No system, database or model
### Subdomains            core / supporting / generic, each with a one-line reason; DIAGRAM: subdomain map or core domain chart
### Glossary              one term per concept, with "is" and "is not", and the words with two meanings. Use the team's own words
### Event classes         MECE: every event belongs to exactly one class
### Business rules        BR#: rule anatomy (rule-anatomy.md): statement, source, type, precedence, owner, sub-objective served, at least one example and one near miss
### Invariants            what must never happen, apart from the rules, each with a source
## Boundaries and contracts   every hand-off between owners, in business words: who hands what to whom, the promise each side makes (what is true after, what must never happen twice, how fast, who answers a failure), the owner on each side; no technology, no schema ([contracts-and-topology](contracts-and-topology.md))
## Requirements             R#, in EARS, each tracing to a BR# or G#
### Quality scenarios       QS#: source, stimulus, environment, response, measure (with source for the number)
## Profiles                 contract + profiles for the scoped segments, with AC# per profile; a first profile only when the owner selected it
## Cross-cutting concerns   privacy, compliance, observability, retention
## Indicators             each with formula, numerator, denominator, exclusions, window, sample size, source and today's value per day over the recent window
## Open questions           Q#: question, owner, what changes with each answer
## Next steps               next stage first, by dependency, no dates
```

## How to get there

1. Reconstruct the situation before writing requirements. From the brief and available evidence, identify who buys or approves, who uses, who benefits, who operates and who supplies the service. One party can fill several roles. For internal or noncommercial work, use the applicable sponsor and service roles. Capture each material party's desired progress, current workaround, burden or risk, success measure, decision authority and incentive. Separate evidenced statements, owner decisions and working A# assumptions. A provider's commercial goal does not establish a user's need.
2. Describe the job in its circumstances. Record the trigger, the task or progress sought, the intended outcome and what currently prevents it. Distinguish business outcomes, user outcomes and provider viability. Identify where incentives conflict and who can decide the tradeoff. For example, higher completed volume can benefit the buyer while increasing the operator's workload. Do not turn the requested technology or a feature into the need itself.
3. Segment only where the problem changes. Compare materially different workflows, buyers, users, channels, scale or operating constraints before choosing a shared scope. Keep each user-named use case visible. A shared interaction mechanism does not establish identical business rules, success measures or willingness to adopt. Propose a first segment only when that recommendation is within the request and the user has not reserved the choice. Label the proposal and its rationale, preserving the other segments unless their exclusion is authorized. Concrete profile details without evidence remain assumptions or questions.
4. Derive goals and requirements through a visible chain, from stakeholder and circumstances to need, intended outcome, G#/BR#, R# and AC#. Give stakeholder/need rows stable local keys if needed, defined in the document. Each requirement must answer a need or binding constraint. Each acceptance check must distinguish successful behavior from a plausible failure. Include a baseline, measurement method and target for an outcome when evidence supports them. Unknown baselines or targets remain A#/Q#/P#, with a way to resolve them. Technical completion alone may not prove the intended outcome.
5. Ask questions that could change the scope, requirement or acceptance decision. Each Q# names the owner, the evidence needed and what changes with the answer. Read existing connected evidence before asking the user to obtain it. Preserve a before-answers draft and record when answers were read when an answer round actually occurs. Apply each answer as a dated D#, close its Q# and explain the change. Without an answer, retain a working assumption and its consequence. A scoped draft may continue with explicit unknowns, but must not claim stakeholder validation or invent approval.
6. Use terminology from the relevant domain and source it when meanings differ. Check vocabulary, subdomains and event classes for overlaps and omissions, with counterexamples from the scoped workflows. Record the result in the trace or series README. Volume and cost numbers carry a dated source. Each R# traces to a BR# or G#, each BR# has an AC#, and the goal traces back to the stakeholder need.

## Method basis

The stakeholder-to-goal chain and outcome measures adapt [NASA's Stakeholder Expectations Definition](https://www.nasa.gov/reference/4-1-stakeholder-expectations-definition/). The distinction between researched needs and assumptions, including the needs of service operators, follows [GOV.UK's learning about users](https://www.gov.uk/service-manual/user-research/start-by-learning-user-needs). The job-and-circumstances lens follows the [Christensen Institute's Jobs to Be Done](https://www.christenseninstitute.org/theory/jobs-to-be-done/). Use these as methods, not evidence that a particular customer's need is proven.

## Diagrams required

Domain story or event timeline (no systems); subdomain map with the reason for each class; one example map per rule that still has questions (rule, examples, open questions). Each diagram has a title, a legend and labeled arrows. A table that lists events is not a timeline.

## Reviewer checks (yes or no)

| # | Check |
|---|---|
| DP-1 | The domain vision fits in five sentences with no technical term |
| DP-2 | Each actor appears once, with need, measure of success and named conflicts |
| DP-3 | A domain story or event timeline exists, with past-tense events and business verbs |
| DP-4 | Each subdomain has a class and a one-line reason |
| DP-5 | The glossary defines each term once with "is" and "is not" and flags words with two meanings |
| DP-6 | Each rule has an ID, statement, owner source, an example and a near miss |
| DP-7 | Invariants are a separate section, each with a source |
| DP-8 | Policies are separate from the commands that trigger them |
| DP-9 | Each outcome has a baseline with source, a target and a measurement method |
| DP-10 | Each requirement points to a rule or a goal |
| DP-11 | The text may name binding choices already made by the user, including a chosen product or framework and constraints; it introduces no solution choices and carries no solution benchmark results |
| DP-12 | The sub-objectives are MECE, each has an indicator, and the split is proved with real cases |
| DP-13 | Every open question has an owner and the effect of each answer |
| DP-14 | Every boundary between owners is named with its promise and an owner on each side; checks CT-1 and CT-2 of [contracts-and-topology](contracts-and-topology.md) pass for this stage |

## Done when

A cold reader can explain whose problem this is, why each party cares, how needs differ across the scoped segments, which outcomes and rules matter, how R#/AC# follow from them, and which consequential claims still need validation. Every boundary has a named promise and owners. The document preserves binding choices, leaves unchosen implementation technology open, and does not silently narrow the user's scope.
