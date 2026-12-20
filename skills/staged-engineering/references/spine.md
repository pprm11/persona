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
| SP-4 | No term, number or name changed meaning between stages; one term per concept across the series |
| SP-5 | The open questions of the earlier stages are either answered, carried with the same owner, or closed with the reason |
| SP-6 | The opening restates the result this stage builds on, and the end hands over what the next stage needs |

The lexical part of SP-1 and SP-2 runs as:

```
python -I scripts/check_spine.py --spine spine.txt --orphan-prefix G --orphan-prefix BR <stage files in order>
```

A separate coherence reviewer answers SP-1 to SP-6 using the working Markdown, spine file and consecutive stages side by side, with the list of items each earlier stage produced. A page-only cold reader answers RE checks instead. Run it for each pair of consecutive stages, and once for the whole series at the end.
