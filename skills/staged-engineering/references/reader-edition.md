# The reader edition: result, not process

A series has two layers. The **working layer** (traces, decisions file, return log, review records, evidence, briefs) records how the work was done. The **reader edition** (each stage document and its page) describes the final result in depth. Nothing moves from the first layer to the second by default. Apply them to every stage, and run the checks at the end of this file before a stage closes.

## What the reader edition contains

- **The final state, in depth.** Rules, model, structure, behavior, data, failure handling, examples. More detail on the result is welcome; detail on the path to it is not.
- **One reader and one question per document.** Name the reader in the opening. Content that this reader does not decide or act on goes to another document. Names appear only as owners of open questions or components, or as sources of rules they have authority over, with an openable link.
- **An opening that says what the document decides**, its state (draft, in review, approved) and who approves. It does not retell the other stages.
- **An end that asks for a decision**: what the reader approves or answers, with the owner. A list of nine open rows is not an end.
- **Each number once, in the stage that owns it**, next to its source. Other stages link to it. A number repeated across stages drifts.
- **Every indicator with its formula**: numerator, denominator, exclusions, window, sample size and source. A baseline over a recent window shows the values per day (or per week) and not only the average. A change reports errors it fixes and errors it creates (false positives and false negatives) separately.
- **Sources the reader can open**: a code line at a commit, a pull request, a ticket, an owner's dated message, a norm, a public page. A number whose only source is a working file states its window and sample size in the sentence, without the file name.
- **Real diagrams** where the stage template requires them: a drawn diagram (Mermaid or SVG) with title, legend and labeled arrows. A row of styled boxes or a table standing in for a sequence is not a diagram.
- **The team's words.** Use the terms the domain owners and the team already use. A new term is allowed only when no existing word names the concept; it goes to the glossary with "is" and "is not". A renamed concept, or a section of word tables with "do not say" columns, is a sign of invented vocabulary.
- **Names as labels.** Stable IDs live in the working layer for traceability. In the reader text, each item is labeled by its short name ("the rule on explicit requests"). An ID may appear as a secondary anchor next to the name only if the user accepts it; an ID is never the only label, and a column of IDs is not a table heading.
- **The delivery language set by the user**, written natively in that language: no calques from another language, no mixed-language headings.

## What the reader edition never contains

| Pattern | Examples | Where it goes instead |
|---|---|---|
| Process narrative | votes, councils, judges, seats, sorters, rounds, "written blind", "the reviewers broke this", "first we thought" | The review records of the working layer |
| Attribution of goals and decisions, including decision dates | "the owner's two goals", "X decided", "Team decision, 20/12/2026", "decided on 20 December" | State the rule or fact only. Record the owner, date and effect in `decisions-rN.md` in the working layer. A dated "as of" belongs only next to a measured number or time-limited fact. Name a person only as owner of an open question or component, or as the authoritative source of a rule with an openable link |
| Tools and models | model names, number of agents, spend, "checked by", "Checked and passes" | A separate method note for the requester, if they ask for one |
| Candidates that lost the process | finalists, discarded runs, "alternatives that lost" tables, "strongest objections that survived" | Nowhere. Engineering alternatives stay where the template asks for them (market study, ADR "options considered", HLD "alternatives of the design"), written as what was compared and why it loses in the design's own terms |
| Revision history | "What changed in revision N", "Revision 4", "earlier versions said", "removed in revision N", stage cards with the revision | Version control, the return log, and a short note in the chat when a revision is delivered. An ADR keeps its status history because that is its content |
| Work-file citations | `04-rules.md`, `trace.csv`, a "Reports cited" section, paths to a local folder, "from a report" | An openable source, or the window and sample size in the sentence. A file name that links to a code host (blob, blame, tree, raw or commit URL) is such a source and passes the check; a bare name does not |
| First person and hedges | "I ran", "I checked its files", "our reading", "we believe" repeated | Plain statements; an open doubt in plain words ("No person has read these transfers yet") |
| Detail for the wrong reader | SQL and types in a page for decision makers; race counts in an HLA | The stage whose reader needs it (usually the HLD) |
| Tables with no decision use | agreement percentages of reviewers, point tables that decide nothing | Cut, or one sentence that says what they decide |
| Repetition | the same numbers in every section, sentences copied between pages, an "In one minute" per page that retells the others | Once, in the owning stage |

## Size

Set a word budget per document before writing, from its reader. A decision page fits in about 2,000 words; a design reference may be longer, split by reader or by component. A document above about 10,000 words, or a page above about 1 MB, is split. Size is checked with `scripts/check_page.py --max-words`.

## Checks before a stage closes

Lexical checks, run on the built page and on the Markdown:

```
python -I scripts/check_page.py <page.html> <stage.md> --min-diagrams <n from the template> \
       --max-words <budget> [--terms-file <language or house terms>.json] [--strict]
```

Hard findings (work files, local paths, process words, model names, revision history, first-person process, attribution) block the stage. Soft findings (internal codes as labels, repeated numbers, size, diagram count) are reviewed one by one, and `--strict` turns them into blockers at the final read. A `--terms-file` adds process, history and attribution patterns of the delivery language and the invented terms found in earlier reviews. Use repeatable `--allow-term` for an exact legitimate matched term or work-file name (for example a system model name or a published README.md at a pinned commit). Use `--series` with multiple files to report numbers appearing across pages; `--strict` makes those findings blockers.

Reviewer checks, yes or no, answered from the page alone:

| # | Check |
|---|---|
| RE-1 | The opening names the reader, what the document decides, its state and who approves |
| RE-2 | The document ends with the decision or answers it needs, each with an owner |
| RE-3 | Nothing on the page tells how the work was done (process, tools, rounds, candidates, review results) |
| RE-4 | No revision history, version tag or "what changed" section |
| RE-5 | Every source can be opened by the reader; no working file is cited |
| RE-6 | Each number appears once in the series, in its owning stage, with its source |
| RE-7 | Each indicator has numerator, denominator, exclusions, window, sample size and source |
| RE-8 | The diagrams required by the stage template exist as drawn diagrams with title, legend and labeled arrows |
| RE-9 | Every domain term is a word the team uses, or is in the glossary with "is" and "is not" |
| RE-10 | Items are labeled by name; no ID is the only label |
| RE-11 | The whole page is in the delivery language, written natively |
| RE-12 | Every section serves the named reader; nothing is there only because it was produced |
| RE-13 | Goals and decisions have no decision owner or date label; the reader edition states the rule or fact only. The working-layer `decisions-rN.md` records owner, date and effect. A dated "as of" appears only next to a measured number or time-limited fact. Names appear only for an open question or component owner, or a rule's authoritative source with an openable link |
