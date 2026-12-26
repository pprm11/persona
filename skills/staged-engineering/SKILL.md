---
name: staged-engineering
description: "Define a product's problem domain, document its as-is, study market alternatives, design its solution domain, HLA/ADRs or HLD, individually or as a traceable engineering series. Use for any one of these design stages or cascading revisions. Code-level domain modeling belongs to implementation skills."
---

# Staged engineering

A design series answers one engineering question (for example, "where should the new notification service run?") in 6 chained documents. Each stage decides only what the previous one allows. The problem domain is the source, and a change to it forces you to re-derive every later stage. The template for each stage is in `references/`.

Terms: **working layer** (traces, decisions, returns, reviews, evidence) and **reader edition** (the documents the audience reads), **spine** (goal, sub-objectives and rules that every stage must use), **stage** (one document of the series), **source** (the previous stage plus the team decisions), **team decision** (an owner's answer, with a date), **Q#** open question, **D#/ADR-#** decision, **trace** (a table: source item, stage element, status).

This skill covers individual design stages and the connected series with its traceability. If your organization has its own procedure for this, follow that and use this one as the generic fallback, or when the user asks for it. Keep any safety and authorization rules that apply. For a team RFC about a decision outside these stage contracts, use your RFC skill if you have one. For a stage written as an RFC, use both and keep the stage contract.

## Two outputs that are never optional

Every stage delivers two things, and everything else in the templates is replaceable detail:

1. **Contracts** at every boundary between contexts, services, jobs and external systems: operation, typed inputs and outputs, preconditions and postconditions, domain errors apart from system errors, idempotency and its key, timeout, retry and backoff, ordering and delivery semantics (at-most-once, at-least-once, effectively-once), the unknown result, auth at the boundary, versioning and compatibility, the owner and a consumer-driven contract test. The problem domain names the boundaries and their promises; the solution domain gives the domain contracts and events; the HLA gives the service and integration contracts with their quality attributes; the HLD gives the exact schemas, state machines and failure handling, including an unknown result.
2. **Infrastructure topology and decoupling**, in the as-is, the HLA and the HLD: services, data stores, queues, schedulers and external systems; which side owns each datum; the coupling of each pair (sync or async, shared data, temporal); how each part is replaced or scaled alone; and a decoupling check (for each component, what breaks if it is replaced and how many others change).

A section of a template can be merged, renamed or cut when a cheaper form answers the same question, and any technology can be swapped. These two cannot be dropped or deferred without an accepted limit (L#) with an owner. Fields, patterns with sources (ports and adapters, outbox, idempotent receiver, anti-corruption layer, bulkhead, circuit breaker, connascence and coupling balance) and checks CT-1 to CT-9 and TC-1 to TC-5: [references/contracts-and-topology.md](references/contracts-and-topology.md). `scripts/check_page.py --stage <stage>` fails a page that lacks them.

## Choose the scope

Infer the requested stage from the user's goal, even when no skill or stage number is named. A request to define the problem domain selects stage 1. Read its template and the shared rules, then produce only that stage. An explicit invocation can name its scope, for example "problem domain only" or "HLA only". Use the table below to route every other individual stage.

For one stage, read the available upstream evidence needed to support it. Missing predecessor documents become explicit assumptions or open questions, with provisional trace entries. Do not generate the missing stages or invent approved decisions. Keep the requested medium, including an inline answer. Adapt series navigation and revision files to the deliverable, omitting links to documents that do not exist. Preserve stable IDs and source-to-output traceability in the answer or its companion trace.

For a full series, cover all six stages. Choose the work order, the returns and the stop rule with [the loop guide](references/loop.md): a change to a running system starts from the as-is. For a revision, identify downstream impacts and use the cascade within the authorized scope. If only one stage is authorized, record affected downstream items as stale or pending and stop there.

Stage 1 describes the problem, actors, vocabulary, business rules, requirements and acceptance checks without choosing a solution. Stage 4 designs contexts, aggregates and invariants without choosing technology. Requests to implement typed domain models, ports, adapters or dependency rules in code belong to domain-modeling and architecture skills. Stage 3 compares ways to reach the scoped outcome for a design decision. Market selection, sizing, pricing or go-to-market strategy without a design decision belongs to business research. When both are requested, keep the business and engineering outputs distinct.

This skill owns the genre: which documents the series has and what each must contain. For writing, building and checking each document (type per part, reader page, linking, diagrams, the three gates), use `artifact-routing` if installed: pass it this skill's stage brief and return its routing line. Otherwise classify the reader need, check sources and accessibility, and build the requested medium using available tools. Do not call this skill back from there.

## The 6 stages

| # | Stage | Answers | Template |
|---|---|---|---|
| 1 | Problem domain (RFC) | What must be true, for whom, under which rules (BR#), requirements (R#), quality scenarios (QS#), acceptance checks (AC#), and the boundaries with their promises | `references/1-problem-domain.md` |
| 2 | As-is | Where each piece runs today; what is LIVE, STALE, ABSENT or NOT VERIFIED, with proof; today's contracts, topology and coupling | `references/2-as-is.md` |
| 3 | Market study | Alternatives, public practices and benchmarks: adopted, adapted, rejected or unresolved; the contract fields and coupling each family brings | `references/3-market-study.md` |
| 4 | Solution domain (RFC) | Contexts, aggregates, invariants (I#), commands, policies, placement, and the domain contracts and events between contexts | `references/4-solution-domain.md` |
| 5 | HLA | Containers, service and integration contracts, topology and coupling, runtime views, deployment, observability, 1-3-1 cost and ADRs | `references/5-hla.md` |
| 6 | HLD | Exact contracts (schemas, state machines, failure handling with the unknown result), topology and coupling per component, routes, data items, algorithms, sequences, failure modes, rollout, tests, technology and POCs | `references/6-hld.md` |

Each stage has working Markdown with IDs and traces, and a reader edition with names instead of IDs. The series README (working layer) holds the index, the decisions, the open questions with owners, the accepted limits (L#) and the revision history. The reader edition has none of the history.

## Three gates: well written, correct, optimized

Every stage, including the test plan (stage 7), passes three gates before it closes. Each gate has its own reviewers and evidence:

- **Well written**: a cold reader understands, checks and decides, and the reader edition passes the [reader-edition](references/reader-edition.md) checks.
- **Correct**: it does what is needed, including when something fails. Evidence: a counterexample, a recalculation, a POC with a negative control, official documentation, a second opinion from another model.
- **Optimized**: the simplest and cheapest way that gives the same guarantees, with the numbers before and after.

Every stage closes with a built-in council: independent read-only advisors who cannot see one another, findings that count on a majority or with executable evidence, and a focused re-check after the fixes. Its size follows the free quota of each provider account, read through an optional `council.quota_command`. Without one, it uses a stated default. It never goes below the deterministic gates. Run `scripts/council_size.py` before each council; procedure, sizing table and fallback: [references/council.md](references/council.md).

For an individual stage, run the same review loop as for a series. Keep the review receipt with the trace. A trace produced by the author alone cannot close an independent review gate. See the standalone review procedure in `references/quality-gates.md`.

Apply the gates directly if `artifact-routing` is unavailable; the stage-specific criteria, the pass rule and how to run them with several agents are in `references/quality-gates.md`. The brief for the correctness gate is in `references/correctness-brief.md`.

## Rules that apply in every stage

They are in `references/cross-cutting.md`. Apply these rules:

1. **Set the delivery language once for the series.** Use the language the user names. If none is named, use the language of the request and say so once. Pass it to every stage and reviewer, and write natively in it. It applies to full documents, appendices, diagrams, controls and downloads presented as the reader edition. Preserve executable identifiers and attributed originals. See the language gate in `references/cross-cutting.md`.
2. **Team decisions do not change.** They live in a decisions file (`decisions-rN.md`, one line per decision, with owner, date and effect on the series). A conflict becomes a Q# with an owner. If the user decides something in the conversation, write it to the file at once: an agent that reads the old file will undo the decision.
3. **No private conversation in a public link.** In the reader edition, state the rule or fact only. Record the owner, date and effect in `decisions-rN.md`. Keep a dated "as of" only next to a measured number or a time-limited fact. No "Person X said", no chat link, no direct message. Do not attribute goals or decisions to people; names appear only for an open question or component owner, or an authoritative rule source with an openable link, per [reader-edition](references/reader-edition.md).
4. **A source for every number and claim**: file and line at a commit, a command, or a dated link. Without a source it becomes a Q#, an A# (assumption) or a P# (proposed value, owner confirms).
   - An owner's answer that contradicts a cited source or the code: apply the decision, open a Q# for the conflict and carry both numbers until it is answered.
   - A conditional decision ("in process if <= 50 ms, otherwise a managed service"): record the condition in the D#, choose by the measured value, and without a measurement treat the chosen branch as a P# with the POC that decides.
   - ID prefixes: BR, R, QS, AC, G, N (non-goal), A (assumption), Q, D, I (invariant), POL (policy), ADR, C (constraint), K (risk), L (accepted limit), AS (as-is constraint), NV (NOT VERIFIED), ALG (algorithm), P (proposed value), TS (test set), POC, DR (as-is drift).
5. **Code with hash and line**: cite `path:lines` read at a fixed commit, never a branch, and turn each citation into a link with the `artifact-routing` script `permalinks.py` (`--sha` is the commit you actually read; `--show` prints every cited line so you confirm it says what the text claims).
6. **Stable IDs**: a new item takes the next number. A removed item stays in the working trace with its reason. Every document opens with "In one minute". Revision history stays out of the reader edition (rule 9).
7. **Never real personal data**: a phone number, national ID or customer e-mail becomes synthetic in the same format. Run the `artifact-routing` script `privacy_scan.py` on the document and on the published page. A verification command never prints a secret: use `kubectl get secret <n> -o jsonpath='{.data}' | jq 'keys'` or `env | cut -d= -f1`, never the value.
8. **Readability**: follow `artifact-routing` (writing rules and the `preserve.py` check that no number, ID, tag or code changed in a rewrite).
9. **The reader edition shows the result, not the process.** No votes, rounds, councils, judges, tools or models, no candidates that lost the process, no revision history, no work-file citations, no "how we checked", no first person. Do not attribute goals or decisions to people; state decisions as dated design facts, with the name exceptions in [reader-edition](references/reader-edition.md). Detail goes into the result, not into the path. Each number appears once, in the stage that owns it, with a source the reader can open. Items are labeled by name, not by code. Terms are the team's. Every indicator carries its formula. [reader-edition](references/reader-edition.md); check with `scripts/check_page.py`.
10. **What a stage defines, every later stage uses.** The goal, its MECE sub-objectives (proved with real cases) and the rules are the spine. Each later stage says what it does with each spine item, and an item no stage uses is cut. Each stage opens where the previous closed. [spine](references/spine.md); check with `scripts/check_spine.py`.
11. **Each stage has its own page and its diagrams.** The problem domain is a page of its own. Each template lists the drawn diagrams its stage needs; boxes made with CSS or a table are not a diagram. The HLA goes beyond C4 (control and data plane, decision and enforcement points, trust boundaries, failure domains). Rules in a decision domain follow [rule-anatomy](references/rule-anatomy.md).
12. **Contracts and decoupled topology in every stage.** See "Two outputs that are never optional" above; a stage that lacks them does not close.
13. **Research the craft, then write, small.** Before writing a stage, read how that document is done well (reference standards, good published examples) and put what it must contain in the brief. Build only what was asked: a plan request yields a plan. Choose the smallest design that the evidence supports.

## Flow to create a stage

0. **Research the craft first** (rule 13): how this kind of document is done well, and what it must contain; then the evidence.
1. **Read the source for the selected scope**: look first for an existing series on the same system and extend it as a new revision. In a series, the previous stages, the decisions file and the code at the cited commit. For an individual stage, use the available relevant evidence and mark missing inputs as described above. For the as-is, read only from the systems (no deploy, no new resource, no config change, no secret printed).
2. **Build the trace** (`trace-<stage>.md`): each source item the stage must answer, the element that answers it, and a status: covered, stale, missing, contradicts or orphan. A stage without a trace is not ready.
3. **Write from the stage template** in `references/`. When other people decide, give neutral pros and cons. When the user asks for a decision, give a 1-3-1 with a recommendation and the reason.
4. **Questions for owners**: list the Q# that only one person can answer, with the owner and what changes with each answer. When the answer arrives, write it to the decisions file and apply the rule or fact in the reader edition without a decision label.
5. **POC when a decision depends on an unproven concept** (stage 6): each POC tests one concept with a pass criterion and runs locally with mocks (moto, respx, k6). The result goes into the HLD with the measured number and what stayed open.
6. **Self-check before closing the stage** (each item with its evidence in `trace-<stage>.md`):
   - every number has a source (file and line at a commit, a dated price list, a team decision) or is marked as a proposal (`P#: proposed value, owner to confirm`); a "series target" without a source does not count;
   - every cited `path:lines` was re-read with `git show <sha>:<path> | sed -n '<a>,<b>p'` and the excerpt says what the text claims;
   - every POC has a negative control that fails without the protection under test;
   - the cost covers the topology of the Deployment section, line by line;
   - no cited command prints a secret value;
   - every boundary in scope has its contract card with the fields this stage delivers, and (as-is, HLA, HLD) the topology and coupling section has the decoupling check (CT-1 to CT-9, TC-1 to TC-5).
7. **Run the reader-edition and spine checks**: `scripts/check_page.py --stage <stage>` on the reader page and reader Markdown if one exists; `scripts/check_spine.py` on the working Markdown of the series so far, then the yes or no checks at the end of the stage template.
8. **Verify** with the `artifact-routing` checks (`preserve.py` if the text was rewritten, `permalinks.py --check`, `privacy_scan.py`, and the page build with no broken anchor and no ID without a definition). The build runs locally even when publishing is not allowed.
9. **Publish** (only when the user authorizes publication): one page per stage, with the problem domain on its own page, plus an index page linking all stages. Build with `artifact-routing` (`reader-page.md`).

## Loop between stages

A later stage can prove an earlier one wrong. Find the stage where the failed premise was made, return there, and redo only what depends on it. Record each return, define the triggers that reopen a closed stage, and stop when the loop does not converge. Open answers become assumptions, not pauses. Work order, returns, triggers, sessions and stop rule: [references/loop.md](references/loop.md).

## When the source changes: cascade

Did stage 1 or a team decision change? Re-derive in sequence, one stage at a time, because each one starts from the previous stage already closed. Details and a ready brief are in `references/cascade.md`. In short: one mid-tier subagent per stage, with a trace and `changes-<stage>.md` (before, after, why, source id). The agent decides reversible design choices and records them. A team decision becomes a question. At the end, the top-tier model reads the whole series and checks the traceability of every R# down to the HLD.

## Subagents and budget

Use a cheap model for mechanical checks, a mid-tier model to read and write one stage, and the top-tier model only for the final judgment of the series. The council of each stage is sized by `scripts/council_size.py` ([council](references/council.md)). Readability rewrites run in parallel, one agent per document. The cascade runs in sequence. State at the start how many agents, which model and the ceiling (or "no subagents" when working alone). Without subagents, the cold reader and the final read become L# in the README, with what the author checked instead. A later stage that finds an error in an earlier one fixes the earlier one, records it in the working-layer `changes-<stage>.md` files for both stages, and re-derives what came after (a short cascade). Give each agent one self-contained brief in a file, with the input and output files and the check command it runs before finishing.

## Known pitfalls

- A term renamer breaks articles ("an Variant") and proper names ("Argo Canary releases"): review the diff.
- IDs from another source (the as-is uses A1, P2 as check ids) collide with the series ids: turn auto-linking off for that stage.
- A list right after a paragraph line, with no blank line, becomes part of the paragraph in Markdown.
- A large artifact (over 1 MB) can be republished to the same link only after reading the whole published page: keep the page lean or plan a new link.

## Diagrams, page and scripts

This skill bundles `scripts/council_size.py` (council size from free quota) and two lexical checks, `scripts/check_page.py` (work-file names, local paths, process words, model names, revision history, first-person process, internal codes, repeated numbers, size, diagram count, and with `--stage` the contracts section and the topology and coupling section with their fields) and `scripts/check_spine.py` (spine items per stage, orphans). Their tests are in `tests/`. Everything else below belongs to `artifact-routing`.

When the user asks to turn existing stages into an artifact or to expand an existing handbook, hand off to the installed artifact-routing skill before choosing a page generator. Carry the working artifact, its source inventory, delivery language and interaction requirements into that handoff. A standalone Markdown stage can still be delivered without a page.

Diagram rules, the published page, linking and the check scripts (`permalinks.py`, `preserve.py`, `privacy_scan.py`, `check.mjs`, `build_page.py`) belong to the `artifact-routing` skill, which may be installed separately. Without it, run the same checks by hand or with your own scripts. This skill keeps no page assets.

## Related

- A defect that keeps returning, corrected step by step, belongs to `measured-correction`, when installed; this
  skill designs systems.
- `artifact-routing` (optional): how each document is written, built and checked.
- A humanize or de-AI writing skill, for text that does not read as machine-written.
- A task-card skill, for the tasks that follow the HLD.
