# Run the series as a loop

The six stages are the reader's order. The work is a sequence with returns: a later stage can prove an earlier one wrong. Use this guide for a series, and only the parts that fit for a single stage. [cascade](cascade.md) covers what to redo after the source changed. This guide covers the order of work, when to go back, and when to stop.

## Choose the work order

| Situation | Work order |
|---|---|
| Nothing exists yet | Problem domain, as-is of the surroundings, market study, solution domain, HLA, HLD |
| A running system changes | As-is with its claims checked, problem domain, options and market study, POC, solution domain, HLA, HLD |
| A design series already exists | Read it first. Write a new revision of the stages that change, and challenge its accepted decisions openly |

- Keep the stage numbers and the published order. Only the order of work changes.
- Move a POC ahead of the solution domain when the whole design rests on one unproven premise. Ask: what is the most expensive thing that could still be wrong, and can a cheap test show it now?
- Work that does not depend on an open gate may start early. It states the assumption it uses.
- Add a stage only when it closes a question that no other stage closes. Contested business rules can justify separate stages for claims, sub-objectives or a pattern benchmark. A mostly technical change rarely does.

## Keep the evidence honest

- Write the definition, the window, the exclusions and the pass and stop limits before reading a result.
- A vote settles an interpretation or a choice. It never changes a measured fact.
- "Not proven" is a valid final answer. "Happened after" does not mean "was caused by".
- Count errors by kind, and report those fixed and those created by a change separately. A net number hides new errors.
- Name the errors that block on their own, whatever the average says.
- Read a live value again before a decision depends on it. A document, a memory note or another session's report is a claim.

## Decide where to go back

Ask one question: **in which stage was the failed premise made?**

| Answer | Action |
|---|---|
| In this stage | Fix the draft and review it again |
| In an earlier stage | Return to the stage that owns the premise, then redo only what depends on it |
| Not clear | Try one round here. If the same finding comes back, return |

Usual returns:

| What happened | Return to |
|---|---|
| A claim used later is false or not proven | As-is |
| A requirement cannot be measured or can be gamed | Problem domain |
| A POC missed its limit | Options; the requirement too if no option can meet it |
| An ordinary change crosses a boundary of the model | Solution domain |
| The detail cannot meet a contract or a limit | HLA, with the next alternative |
| A boundary has no contract, or a contract field cannot be met (no idempotency key, no way to resolve an unknown result) | The stage that owns that boundary: problem domain for the promise, solution domain for the domain contract, HLA for the integration contract |
| Replacing or scaling one part forces changes in others | HLA, topology and coupling; the solution domain if the coupling comes from the model |
| A release moves an indicator the wrong way | Roll back first, then the stage that owns the premise |

Before returning, write one sentence with the premise that failed and its evidence. Log date, from, to, premise and result in `return-log.md`. The reader documents show only the current state.

## Return across the series

When the later stage changes an item defined earlier (a sub-objective split, a rule, a term), re-run the spine check on all stages after the one that changed, and the coherence checks of [spine](spine.md). Also run the check between consecutive stages whenever a stage closes: an item that the new stage drops or invents is a return to the stage that owns it. Plans are living: update the plan, stage order and pending documents when a stage produces new information, and keep the plan's own list of documents in step with what was built.

At series end, follow each material thread across all applicable stages, including nonconsecutive dependencies, using the coherence pass in [quality-gates](quality-gates.md). Return to the owning stage when evidence changes a premise; record unresolved conflicts and their owners rather than silently choosing a source.

## Define the triggers

A return must not depend on memory. List the signals that reopen a stage, each with a limit and the moment it is checked:

- an input of a closed stage changed: at closing, record the commit or hash of each input, and compare before the next stage closes;
- the running system changed inside the scope;
- an owner changed or confirmed a rule;
- a measured value left the interval recorded in the as-is;
- an open question still blocks a stage that wants to close.

A trigger asks for a new look. "Checked, nothing changes" is a valid result, and it goes in the log.

## Open answers do not stop the work

Go on with a working assumption (A#) when the choice can be undone. Record who answers, what changes with each answer, and keep the assumption in one place in the design. Nothing that depends on it reaches production before the answer. Put decisions that only the user can take in one list, each with a recommendation and what waits for it, and ask them together.

## Close or stop a stage

1. Draft, then the stage council ([council](council.md)): independent reviews sized by free quota, after the deterministic gates. Every review covers the two core outputs, contracts and topology with coupling, with checks CT-1 to CT-9 and TC-1 to TC-5 of [contracts-and-topology](contracts-and-topology.md); a stage with a blocking finding there does not close, whatever else passes. Reviewers do not see each other's findings. Three lenses are enough when the choice is easy to undo. Add lenses for choices that are hard to undo.
2. Fix blocking findings and record the rest. Repeat until none remains.
3. Stop when findings grow for two rounds, when two fixes with the same premise fail, or when the same premise returns twice. Write the premise, the numbers by round and the cause. Decide if the choice is reversible and in scope; otherwise ask.
4. Before closing, answer: "what did we learn here that makes an earlier stage wrong?" Write the answer, even when it is "nothing".

After each stage, review the plan: is there a stage that no longer changes a decision, one that is missing, or a proven gain that can ship without waiting? If the plan changes at every review and no stage closes, find the cause before continuing.

## Split the work across sessions

- One orchestrator briefs, checks and decides. One session owns one stage and is the only writer of its files.
- Start few sessions. Two that can run independently beat many that wait for each other.
- A brief names the question, the inputs, the output file, what the stage must not contain, the limits and the done condition.
- Share a folder with the plan, decisions, questions and the return log. A finished stage goes straight to the session that needs it.
- A session's report is a claim. Open the output before accepting the stage.

## Loops inside and between stages

- **Inside a stage**: draft, independent review, fix, repeat until the pass rule holds or the stop rule applies.
- **Between stages**: a return, as above. Decide at the start of each stage which kind of return it can trigger, and write the triggers in the plan. If the choice of loop can wait until the moment, say so in the plan and decide then.
- A panel of reviewers that refines a split or a design runs in a loop with a review, and ends with the stop rule above.

## Ship small proven fixes early

A fix need not wait for the series when its cause is proven, it is small and reversible, its errors created and fixed were measured, and it does not make the later design harder. It still needs the normal authorization to publish.
