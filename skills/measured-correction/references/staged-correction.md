# Staged correction

One deliverable per stage, then stop. Only the owner's clear yes to that deliverable opens the next stage. An ambiguous reply, a compliment or silence does not. Start at stage 1, unless this continues the same cycle with deliverables the owner already approved. Work done before without that approval is input only. A skill called inside a stage delivers only what that stage asks.

| Stage | Deliverable | Passes when | Come back here when |
|---|---|---|---|
| 1 Plan | Scope, stages, budget, who decides | Every request of the owner has a stage | A request has no stage |
| 2 Problem | Each sign with a paraphrased example that exposes no real record, count, uncertainty and unclear cases; what is in, out and unknown | An outsider understands it, with no cause or solution in it | A new sign, or a wrong count |
| 3 Cause | Per sign, the proof or "not proved"; the rejected hypotheses; the other places with the same mechanism; the check that let it pass | Every sign in scope has a cause that passes the checks below. A sign without proof stays in this stage with a plan to get it, unless the owner takes it out of scope; a yes does not replace proof | A failure no proved cause explains |
| 4 Scenarios | The expected result per combination and order of events, with "unknown" apart from "no" and today's right cases included | Every reachable case has a test or a reason to be out | A case outside the list, or a doubt about a rule |
| 5 Today | Who writes and reads each fact, why each odd rule exists, what else changes if it is touched | Each effect is proved, refuted or suspected, and becomes a check in stage 6; nothing is proposed | A reader or effect not on the map |
| 6 Proof | Tests; accepting and rejecting limits per kind of error; a separate limit for cases that were right; repetitions and unseen cases; all fixed before the design. Any rejecting limit reached prevents adoption | The test of the defect fails today for the right reason; the tests of today's right cases pass, and each turns red when a defect is planted in what it covers | It passes with the defect alive |
| 7 Solution and risks | Options that remove the cause, compared with doing nothing and with the smallest change; per risk the measure, limit, mitigation and owner | No known case breaks the design; the owner accepts its size and remaining risk | A case breaks it, or a risk has no measure |
| 8 Code and release | The change, focused and required full tests passing before any expensive evaluation, the full proof with a before/after table under equal conditions, and a rehearsed way back, then stop. Release needs its own yes | Every limit holds, unseen cases too; after release the numbers stay inside the window set before | The code needs something the design did not say. Limit crossed after release: stop and call the owner |

- Start each stage by reading the approved deliverables. End by saying what it confirms, changes or contradicts in them.
- When something fails, go back to the stage where the error was born and redo only what depends on it. Tell the owner what fell before redoing it. Each redone deliverable needs a new yes. Limits never change to avoid a return. A second return to the same stage stops the work until the owner decides.
- Close each stage with independent reviewers, each with a different lens and no sight of the others. Evidence closes a finding; agreement does not. At most 3 rounds, fewer if findings stop falling; what still blocks goes to the owner with the numbers. Without reviewers, tell the owner the stage was not reviewed; only the owner can accept that gap.
- Write each deliverable for a person: conclusion first, about one page, plain words, no internal codes, no story of the process, and what is not proved.

## Stage 3 checks

Use [root-cause](../../root-cause/SKILL.md) through step 4 if installed. Otherwise: write the prediction, the rejecting limit and the repetitions before each run; change one thing at a time; reproduce the failure, remove the suspected cause and put it back: the failure must go and return, or the cause is not proved; test the strongest rival, or say why none exists when the trace or log itself proves a single cause; compare with the cases that came out right; run a prediction in each other place with the same mechanism; find the check that passed while the defect lived, and any test that requires it.
