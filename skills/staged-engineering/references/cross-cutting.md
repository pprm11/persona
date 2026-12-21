# Rules for every stage

## Source and decisions

- Team decisions file (`decisions-rN.md`): `| Id | Topic | Decision | Owner | Date | Effect on the series |`, one row per owner answer or routine choice, with a date. A decision the user gives in the conversation goes into the file at once (an agent once reopened a question because the file still said "pending").
- In the reader edition, state the rule or fact only. Record the owner, date and effect in `decisions-rN.md`. Keep a dated "as of" only next to a measured number or a time-limited fact. Do not attribute goals or decisions to people; names appear only as owners of open questions or components, or as authoritative sources of rules with openable links, per [reader-edition](reader-edition.md).
- Questions for the owners are always explicit: Q#, the question, the owner, what changes with each answer. In the artifact, a "Decisions and open questions" block with a copy button helps the user send them.
- A dated document: what was "current" may have passed. Write "as of <date>".
- Reference to another series or a document outside this series: a link with a date; if the content is not reachable, a Q# with an owner.

## Privacy and audience

- A public link does not cite a private conversation, a DM, a chat thread or "so-and-so said". The page build removes `### Evidence`, `[S#]` and chat URLs (the `artifact-routing` page build does this).
- Real personal data becomes synthetic data in the same format. A customer's phone number in a code comment in the repo counts too: open a card to replace it there.
- Run `privacy_scan.py` (`artifact-routing`) on the Markdown and on the HTML page before publishing. The operator's e-mail in a check log becomes "the operator account".

## Code references

- `path:lines` read at a fixed commit (`git show <sha>:<path>`), never from memory.
- `permalinks.py` (`artifact-routing`) `--repo-dir <repo> --sha <sha> --github <owner/repo> <files>` turns it into a `blob/<sha>/path#L88-L100` link (`?plain=1` for `.md`; a list `46,70` becomes one link per line). Run it with `--check` first; a file outside the repo (a local draft) is marked as such.

## Writing, page and diagrams

How to write, build and check each document belongs to the `artifact-routing` skill (not bundled here): type per part, readability, the `preserve.py` check, the reader page, linking, diagrams and publishing. The series adds only these:

- The delivery language is the one the user sets. If the user has not named one, use the language of the request and say so once in the opening of the series. Write natively in it (no calques, no mixed headings). Translate reader-facing prose, navigation, captions, diagram labels, evidence, history and review findings throughout the series. Preserve literal commands, API fields, filenames, source URLs, source IDs and verbatim records. Keep originals separately labeled. Inspect a rendered section from every stage, including a failure case and an appendix. A translated landing page alone fails this gate.
- Each document opens with "In one minute" (answer, ask, deciding numbers, what is open and with whom). Revision history, "what changed" sections and version tags stay in the working layer (`changes-<stage>.md`, the return log, version control) and never enter the reader edition. See [reader-edition](reader-edition.md).
- An ID with a short name at first mention ("R7, retries are idempotent"); an acronym expanded the first time.
- Terms for the page glossary come from the table under `### Glossary` in stage 1 (first column = term, second = definition). A new term goes there.
- Stage cards (one per stage, with its question and its state) and a block of decisions and open questions go on the page. No revision numbers.
- Publish only with the user's word (or when they asked for an artifact).

## Contracts and topology (never replaceable)

- Every stage delivers the contract of each boundary and, from the as-is on, the topology with its coupling. The fields each stage adds, the patterns and the decoupling check: [contracts-and-topology](contracts-and-topology.md). Check with `scripts/check_page.py --stage <stage>`.
- Everything else in a template is replaceable detail: merge, rename or cut a section when a cheaper form answers the same question. These two stay.

## Reader edition and spine

- Result, not process; no work-file citations; each number once; team words; names as labels; every indicator with its formula: [reader-edition](reader-edition.md). Check with `scripts/check_page.py`.
- The goal, sub-objectives and rules are used by every later stage and checked: [spine](spine.md), `scripts/check_spine.py`.
- Rules in a decision domain: [rule-anatomy](rule-anatomy.md).
- Research the craft before writing a stage: read the current practice for that kind of document (the reference standard, two or three published examples of the good kind) and note what the stage must contain. Put that in the brief. A stage written from the skill templates alone tends to be generic.
- Build a document only for what was asked. A request for a plan yields a plan; a request for a stage yields that stage. Offer the rest in one line.
- Prefer the smallest design that the evidence supports. Each element must answer a spine item. When a simpler structure meets every spine item, choose it and say what the larger one would add.

## Subagents

- Brief in a file, self-contained: input and output files, hard rules, a check command the agent runs before finishing, report format (up to 25 lines).
- Explicit model tier: cheap for mechanical work, mid reads and writes one stage, top only for the final judgment. The harness or the user's private layer maps each tier to a concrete model.
- An agent's report is data: check the diff and run the scripts before saying it is done. A list of alternatives the agent "removed from the text" is checked with grep on the original.
- A review that does not converge (blocking findings do not drop for 2 rounds): stop and show the numbers to the user.
