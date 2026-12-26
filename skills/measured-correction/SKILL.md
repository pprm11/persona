---
name: measured-correction
description: "Correct evaluation failures or defects with a measured before/after comparison. Use the staged form when a fix already failed and the defect came back (unless the correction is small and easy to undo), when the change is hard to undo, or when the owner wants to approve each step."
---

# Measured Correction

## Choose the cycle

Choose before diagnosing, and say in one line which one and why.

- **Staged** ([staged correction](references/staged-correction.md)): the owner asks to approve each step, or the change is hard to undo. Also when a fix for the same symptom already failed, unless the correction is small and easy to undo.
- **Short** (the rest of this file): everything else, including a small reversible fix that recurs.

If the owner did not ask to approve each step, the change is not known to be hard to undo and the size of the correction is unknown, start short. Once the cause is proved, choose again before correcting.

## Diagnose

Record the baseline, rubric, sample, costs and conditions needed for a comparable rerun. Cluster failures, count cases and their weight in the metric, and show representative paraphrased evidence. A symptom cluster may have several causes. Use [root-cause](../root-cause/SKILL.md), if installed, to reproduce and test causal hypotheses; otherwise test competing causes directly. Label unproven causes as hypotheses.

## Decide

Compare options for a cause only after that cause is proved; an unproved one keeps its plan to get the proof and does not hold the others. For each material cause compare feasible options: what changes, affected cases, risk, cost and whether it addresses the cause or contains the symptom. Include a root correction when feasible. Recommend only when requested or appropriate to the decision; obtain the user's choice when it belongs to them. Follow established product behavior when that is the governing source, and surface an unresolved decision rather than inventing one.

## Implement and measure

Before the run, write for each kind of error the result that accepts and the result that rejects, and a separate rejecting limit for cases that were right. Any rejecting limit reached blocks adoption, whatever the total says; a result between the two goes to the user. For each material risk of the chosen change record the measure, the limit, the mitigation and the owner.

Make scoped changes and meaningful offline tests; do not expose real examples. Run focused and required full tests before an expensive evaluation. Repeat the affected cases and a reproducible regression sample under equivalent conditions; record seed, versions, rubric and both results. More rounds are useful where variance matters. Report improvements, regressions and uncertainty; investigate or revert a worsening change within the user’s authorization. Do not claim an improvement solely from a changed setting. Provide a before/after table and remaining failures.
