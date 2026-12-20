# The spine: what one stage defines, every later stage uses

The series is one argument. The goal, its sub-objectives and the rules defined in the problem domain are its **spine**: every later stage says what it does with each spine item, and checks that nothing was dropped on the way. A split that no later stage uses is padding: either use it or remove it.

## Build the spine in stage 1

1. **One goal, stated as an outcome** with its indicator (formula, baseline, target, date).
2. **Sub-objectives as a MECE split of the goal**: mutually exclusive (one failure belongs to one sub-objective) and collectively exhaustive (every way to miss the goal falls under one). Each has its own indicator with a formula, its baseline, its target and what "reached" means (for example, a number of consecutive normal days plus a person reading a sample).
3. **Prove the split**: take real failure cases from the as-is evidence and place each one in exactly one sub-objective. A case that fits two shows an overlap; a case that fits none shows a gap. Record the placement in the working layer and the result (cases placed, overlaps, gaps) in the stage.
4. **Rules, invariants and requirements hang from the spine**: each one names the sub-objective it serves. A rule that serves none is out of scope or a question.
5. Write the spine file of the working layer (`spine.txt`, one ID and short name per line). It is the input of `scripts/check_spine.py`.

When the split is contested, produce it by independent proposals and review, and keep that process in the working layer. The stage shows only the final split and its proof.

## What each later stage does with every spine item

| Stage | For each sub-objective, rule and requirement |
|---|---|
| 2 As-is | Today's value of its indicator, per day over the recent window; what meets it and what violates it, with proof and examples |
| 3 Market study | How each option family reaches or fails it; the criteria of the comparison come from the spine, not from a generic list |
| 4 Solution domain | Where it is guaranteed: the context, aggregate, invariant, policy or decision that owns it, in one place |
| 5 HLA | The structure that enforces it: the decision point, the enforcement point, the quality scenario and its fitness function |
| 6 HLD | The algorithm, data, test and production signal that prove it; the coverage table lists every item |
| Plan | The pieces that move it, in order, and how much of the gap each closes |

Each stage has working Markdown with IDs and traces, and a reader edition with names rather than IDs. Run `check_spine.py` on working Markdown; run `check_page.py` on the reader page and reader Markdown if one exists. Each stage carries a table "per objective" in its working Markdown (spine item, what this stage does, where) and shows its reader the same content by name. An item outside a stage's scope gets an explicit line, `n/a: <ID>: <reason>`, never silence.

## Narrative coherence

Each stage opens where the previous one closed: its first section restates in one or two sentences the result it builds on (the constraint, the gap, the chosen family), by name and with a link, and then adds what is new. The reader should never find a concept that appeared earlier and vanished, or one that appears from nowhere.

Coherence checks at every stage close, answered in the trace:

| # | Check |
|---|---|
| SP-1 | Every spine item has a row in this stage, or an `n/a` line with a reason |
| SP-2 | Every element of this stage traces to a spine item or to a binding constraint (no orphan) |
| SP-3 | Every as-is constraint, market verdict and decision of the earlier stages that applies here is used, or its non-use is stated |
| SP-4 | No term, number or name drifts in meaning between stages without a defined, traced change; one term per concept across the series |
| SP-5 | The open questions of the earlier stages are either answered, carried with the same owner, or closed with the reason |
| SP-6 | The opening restates the result this stage builds on, and the end hands over what the next stage needs |
| SP-7 | Every applicable item defined upstream has a substantive downstream use, an explained exclusion, or an explicit unresolved gap |
| SP-8 | Values for the same quantity agree across stages, or their differences and comparable scope are explained |
| SP-9 | Each material term keeps its meaning, or a change is defined and traced |
| SP-10 | Each applicable open question remains visible with its owner and disposition |
| SP-11 | Sources supporting material upstream claims remain traceable where those claims are used later |
| SP-12 | Material contradictions between sources are reconciled or recorded as unresolved with an owner |

How to check, using the working trace and source locations:

- **Items (SP-7):** list upstream decisions, goals, rules, constraints, findings, removed items and risks (a removal maps to a decision, a risk to a constraint or finding); match each to its downstream effect. A mention alone is not a use. Record justified non-applicability and gaps.
- **Numbers (SP-8):** compare each labeled quantity with its source, unit, population, window, denominator and status. Explain differences only with evidence; otherwise retain both and open a question.
- **Terms (SP-9):** compare definitions and examples across stages; record an intentional change and its consequences.
- **Questions (SP-10):** compare question registers and decisions; trace each answer or closure, or carry the question and owner forward.
- **Sources (SP-11):** follow decision-driving claims back to their sources and forward to their use. Link the source or its trace; explain why a source no longer applies.
- **Contradictions (SP-12):** read both cited passages in context, record the conflict and evidence for its resolution; if authority or facts are unclear, retain both and assign the question.

The lexical part of SP-1 and SP-2 runs as:

```
python -I scripts/check_spine.py --spine spine.txt --orphan-prefix G --orphan-prefix BR <stage files in order>
```

A separate coherence reviewer answers SP-1 to SP-12 using the working Markdown, spine file and consecutive stages side by side, with the list of items each earlier stage produced. Record source and destination locations, status (used, excluded with reason, missing, changed or contradicted), evidence and disposition. Verify matches in context: lexical hits are candidates, not proof of use or agreement. A page-only cold reader answers RE checks instead. Run it for each pair of consecutive stages, and once for the whole series at the end.
