# Plain explanation: for non-technical and mixed readers

A variant of [Explanation](explanation.md) for a reader who must understand a technical cause without reading code. Typical readers: a manager deciding whether to ship, a client, a sales or operations lead, or a mixed room where engineers also read along. The question stays bounded and the acceptance check of `explanation.md` still holds. What changes is the order of the page and the devices that carry the argument. A worked page is `assets/templates/explanation-plain.html`.

Use it when the reader's decision depends on the cause but the reader does not know the system's vocabulary. Keep the standard explanation when the readers are the people who will change the code.

## Choose the variant by the reader

A request for a comic, a strip, panels or a page "like that other one" sets the medium. It does not set the variant. Pick the variant by who reads:

| Reader | Variant | Strip content |
|---|---|---|
| Does not know the system (manager, client, operations) | Metaphor strip, blocks 1 to 9 below | One everyday metaphor, real names mapped once |
| Knows the system (the team that owns or reviews the code) | Technical strip, see [Technical strip](#technical-strip) | The real code path, one state change per panel, no metaphor |
| Mixed room | Metaphor strip, plus a technical strip inside block 8 | Both, each complete on its own |

When the reader is not stated and the request comes from an engineer about a system they work on, use the technical strip. A metaphor for readers who know the code costs them a translation step and hides the line they need to change.

## Page order

| # | Block | Content | Rule |
|---|---|---|---|
| 1 | Hero | The problem in one sentence, in plain words, with the consequence for a person (who waits, who loses what) | One sentence. No system names, no numbers unless the number is the news. Bold the consequence |
| 2 | Story in panels | An everyday metaphor told in two to four drawn panels, one caption each | See Metaphor and Panels |
| 3 | What the test showed | Counted marks: one mark per affected item, for the current state and for the change, one row per run | See Counted marks |
| 4 | Why only here | A short table: the current state against the change, one row per difference that matters | Three to five rows. The last row names the gap. Prose under the table says it in one sentence |
| 5 | Proven and probable | A callout that separates the effect the test proves from the cause the author inferred | Always present when the cause was not tested directly |
| 6 | The fix | One card: what to change, in the metaphor first, then the real name of the thing to change, and whether it was tested | One card, no options list |
| 7 | What it also does well | A table of the gains or remaining strengths, with the same two columns as block 4 | Present when the reader might drop the whole change. Ends with the recommendation |
| 8 | Technical terms | The same argument for engineers: mechanism, files and lines, how to reproduce, what would confirm the cause, untested cases | Separate block, collapsed `<details>` or its own tab. Never mixed into blocks 1 to 7 |
| 9 | Fine print | Where it ran, the limits of the test, and where the raw data lives | Bulleted, one line each. Name the folder, run ids or link of the raw data |

Blocks 3 and 5 can swap when the test result is the news. Leave out a block that has no content. Never leave a heading with filler.

## Metaphor

- One metaphor for the whole page, taken from daily life (a post office, a mailroom, a kitchen, a queue at a counter). Each actor in the system gets one role in it.
- Map every role to the real name once, in the paragraph before the panels: "the bin is the Live log, the clerk is Driftwood". The technical block uses only the real names.
- The metaphor carries no fact that the system lacks. If the story needs a detail the system does not have (a clerk who gets tired), change the story.
- Keep the real numbers real. A count of tries, a limit or a time from the system appears in the panels with its true value.

## Panels

- Two to four panels, one beat each: the normal case, the trigger, the failure, the consequence for a person. The fix goes in its own card, not in the strip.
- Each caption opens with a bold numbered title ("**3. The bin overflows.**") and says the claim in one or two sentences. The drawing illustrates. The caption carries the meaning.
- Each `<svg>` has `role="img"` and an `aria-label` that says what the panel shows.
- Draw with `currentColor` and the page tokens, so the strip works in light and dark. Mark the failing element with one warning color, and also with a shape or label, never color alone.
- Label budget, sizes and the gate are in `diagrams.md`, Hand-drawn SVG figures. Run `scripts/svg_gate.py` on the page. A nonzero exit blocks handoff. Look at the render at desktop and phone width.
- Lay the panels out in a responsive grid (two per row on a wide screen, one on a phone).
- Give each panel `class="diagram"`, an `id` and a `data-caption`, so the reader adds the figure bar with Expand, zoom and Copy link.

## Keep the reading aids

The plain page is still a reader page. Build it with `scripts/build_page.py --autolink` (`reader-page.md`) and never publish the lean source or a hand-written page without the reader. The build adds what a non-technical reader needs most:

- a hover popover on each system name;
- a click from the term to its definition, and a back button to return;
- zoom on every panel.

Put the three or so system names from the story in a short `dl.glossary`, each definition tied to its metaphor role. After the build, check three things: each panel has its figure bar, a term opens its popover, and following a link shows the back button.

## Counted marks

- One small square per affected item (a lost message, a failed request, a full disk). The reader sees the size of the problem without reading a number.
- Two boxes side by side: the current state and the change, with the same rows (runs) in the same order. Each row: run label, the marks, the count right-aligned in tabular figures.
- A row with zero shows the word "none", not an empty space.
- Under each box, one line with the total and its denominator ("100 of about 1,170"), and a ratio a person can hold ("about 1 in 12") when it helps.
- Use marks up to about 100 per row. Above that, give each mark a stated unit ("each square is 10 messages") or use a bar.
- Generate the marks from a `data-n` attribute with a few lines of script, so the count in the markup is the single source. The visible number next to the marks is the same value.
- Add one sentence for what did not fail in any run, when it rules out a cause ("no message was lost when saving").

## Proven and probable

Write the separation in its own callout, near the cause: "The test proves the effect, three times: ... The cause comes from reading the code and the configuration." In the technical block, tag the mechanism as inferred and list what would confirm it. Never let the cause read as measured when only the effect was measured.

## Writing

- Short sentences, everyday words, the same word for the same thing on the whole page. Introduce at most three system names in blocks 1 to 7, each tied to its metaphor role.
- Numbers keep their source, and the fine print says where they came from. No invented numbers. Sample data is labeled on the page.
- Close on the recommendation or the next action, not on a summary.

## Acceptance check

Give blocks 1 to 7 to a cold reader with no knowledge of the system. The reader can then say:

1. What goes wrong and who notices.
2. When it happens and when it does not.
3. What the fix is.
4. What is proven and what is only probable.
5. Why the change is not simply dropped, when block 7 exists.

An engineer, reading block 8 only, can reproduce the test and name the line to change. Record the answers against a key, as in `quality-gates.md`.

## Technical strip

The same page devices (hero, panels, counted marks, proven and probable, fine print, reader build) for readers who know the system. The panels replace the metaphor with the mechanism itself.

**Page order.** Hero with the defect in one or two sentences using real names. Then, for each defect, these blocks in order:

1. A setup paragraph that names the components the strip uses.
2. The strip.
3. Counted marks.
4. The proven and probable callout.
5. Where it is in the code: file, function and the deciding line.
6. The fix as a code block, with a status line: designed, tested in isolation, in a pull request or shipped.

With two or more defects, end with a side-by-side table: trigger, effect, what is lost, already present before the change, fix, status.

**Panels.**

- Three or four panels per defect, one state change each, in execution order: the state before, the trigger, the line that decides, the observable result.
- Draw what the code has: components, queues, connections, rows, function calls, the condition that branches. Label them with the real identifiers in monospace (function names, fields, event names, the exact error text).
- Put the deciding line or condition in its own box with the warning color and a label, for example `if (!targets.length) return` or `socket = null`. The reader should find the line to change from the strip alone.
- The caption opens with a bold numbered claim and then says, with the identifiers, why this step leads to the next. Do not describe the drawing.
- State the trigger at the generality the code supports. If several calls reach the faulty line, name all of them, not only the one seen in the log.
- Shorten a long identifier to its meaningful part (`sql.begin(...)`) before you shrink text. Monospace below 10 px is unreadable on a phone. Run `scripts/svg_gate.py` and look at the render at phone width, because column headers and long calls overflow first.

**Evidence.**

- Every panel traces to a file and function, or to a log line. The section after the strip lists them.
- Copy every count from the raw result file, then check each total against it again before the build. A total retyped from memory is the most common wrong number on these pages.
- When the cause comes from reading code and only the effect was measured, say so in the callout. When an isolated reproduction proves the cause, show the reproduction code and the result counts with and without the fix.

**Glossary.** Define only the few concepts the strip relies on (for example consumer, ack, transaction), so the popovers help a reader from a nearby team. Do not define names the whole team uses every day.

**Acceptance check.** An engineer from the team reads only the strip and its captions. They can then say what triggers the defect, which line decides it, what is lost and what the fix changes. Reading the rest of the section, they can reproduce it.

## Common failures

| Failure | Fix |
|---|---|
| Hero names components or settings | Rewrite it as what a person sees: who waits, what is lost |
| Two metaphors, or a metaphor that changes roles midway | Pick one; map each role once |
| Captions that describe the drawing ("a box with arrows") | State the claim the panel makes |
| Marks without the count, or a count without the denominator | Add both: the marks for the eye, the number for the record |
| Technical detail leaks into the story | Move it to the technical block and leave the plain sentence |
| The inferred cause reads as measured | Add the proven and probable callout and tag the mechanism as inferred |
| Fine print without the raw data location | Name the folder, the run ids or the link |
| A metaphor strip for readers who know the code | Use the technical strip. The request for a comic set only the medium |
| Technical panels that show boxes without the deciding line | Draw the condition or assignment that decides, in the warning color |
| The trigger names only the instance seen in the log | Name every call that reaches the faulty line |
| A total on the page differs from the raw result | Copy counts from the file and recheck totals before the build |
