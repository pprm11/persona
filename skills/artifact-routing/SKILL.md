---
name: artifact-routing
description: Invoke BEFORE writing or publishing any artifact page, HTML report, explainer or diagram, even when the user names no format and after the host's own artifact guidance. Routes each part to its Diataxis type (tutorial, how-to, reference, explanation), one type per tab when they share a page, then writes it, builds it with the reader (term popovers, links to definitions, back button, figure zoom) and checks it. Other media use the same routing plus a medium skill. Use when drafting, publishing, expanding or rebuilding an artifact, including pages a local script or generator builds, including a comic or panel strip that explains a bug or mechanism.
---

# Artifact routing

This skill decides HOW an artifact is shaped, written, built and checked. It does not decide WHICH documents a project needs or what each must contain: that belongs to a genre skill (for example a staged engineering series, an RFC, an ADR, a PR description, a task card). When a genre skill calls this one, reuse its brief and return the routing decision; do not call it back.

Apply the routing when creating or materially redesigning an artifact. For a small edit, keep the existing artifact and scope and classify only for the handoff line. Keep the requested medium, format and constraints. A requested draft does not authorize publishing or any other external action.

## Build before publishing

A page is never published without the reader. Build it with `scripts/build_page.py --autolink` and publish the built file (`references/reader-page.md`). Without the build the page loses term popovers, links to definitions, the back button and figure zoom. Before publishing, check that the built file contains the reader script (the text `Reader: reading aids`). The host's own artifact guidance picks the artifact type and states host limits. It does not replace this build.

## Resume the artifact workflow on scope changes

Treat a request for the complete artifact, added sections, a translation or a rebuild from source as a continuation of the existing artifact workflow. Before writing a generator, inspect the last working page and its build entry point. For an interactive HTML reader, open `references/reader-page.md` and `references/diagrams.md` and reuse the reader assets. If the selected host exposes a native artifact quickstart, consult it first and combine its host constraints with the reader contract. Record which path actually ran.

Expand the content manifest inside the existing build. Keep intermediate outputs away from the delivery path. Verify the candidate against the source figure inventory and exercise a definition, a figure and cross-section navigation in the final reader before replacing the previous edition. A redesign that intentionally changes a feature must say which reader need it serves.

## Three axes, one owner each

| Axis | Question | Owner |
|---|---|---|
| Type | What does the reader need to do with this part: learn, act, look up, understand? | this skill, `references/<type>.md` |
| Genre | Which document is it and what must it contain (RFC, ADR, runbook, API reference, test plan)? | the genre skill, if any; otherwise the skeletons in the type files |
| Medium | Page, deck, sheet, diagram, chat reply | this skill for pages (`reader-page.md`); a medium skill for the rest |

## Identify the reader and the use

Infer the reader and the occasion from the request and from direct evidence about the reader. A role or title alone does not prove familiarity. Requester, reader, reviewer, decider and maintainer can be different people; separate them when it changes the result. If a material ambiguity cannot be resolved, ask one precise question; otherwise proceed with the best-supported reading and say what you assumed.

## Set the delivery language

Honor an explicit deliverable language first. Otherwise inherit the language policy of the document genre or source series. Engineering artifacts default to English even when the conversation is in another language. For other artifacts without a genre default, infer the audience language from the brief. Apply it to every reachable reading surface, including search, navigation, technical narrative, diagrams, tables, evidence, history and empty states. Template examples and source languages do not set the output language. Keep technical identifiers and executable contracts exact. Label original-language downloads explicitly, and offer the complete localized reading edition on the page. Test language consistency after opening each kind of document; checking the shell alone misses embedded foreign-language bodies.

## Pick the type, per part

Every part of an artifact gets exactly one of four types, chosen by the outcome the reader needs and the acceptance check, never by file format or genre. The four come from [Diataxis](https://diataxis.fr/); applying them to every artifact (code, visuals, decks, sheets) is this skill's adaptation.

| Type | The reader | Accepted when | Read |
|---|---|---|---|
| Tutorial | learns by doing a guided, safe exercise | the learner reaches the promised outcome and can repeat it | `references/tutorial.md` |
| How-to guide | gets a real task done | the task is done and verified under the stated conditions | `references/how-to.md` |
| Reference | looks up a reliable fact | the reader finds the property and reads it correctly | `references/reference.md` |
| Explanation | understands why, how it fits, what the trade-offs are | the reader can state the relationship and its limits, or decide | `references/explanation.md`; for a comic or panel strip, or for non-technical or mixed readers, also `references/explanation-plain.md` (it picks the metaphor or the technical strip by reader) |

There is no fifth type. A diagram that helps locate properties is Reference; one that shows causality is Explanation; an executable tool that does a task is a How-to; a ready-to-use asset is classified by its practical use and delivered without tutorial text.

## One artifact, several types in tabs

When one reader on one occasion needs more than one type (for example install it, look up a flag, understand why), build one page with one tab per type instead of mixing them in one flow.

- Each tab has exactly one type, its own skeleton and its own acceptance check. Do not let explanation leak into how-to steps or instructions into reference tables; move it to the right tab and link.
- Order the tab bar Tutorial, How-to, Reference, Explanation, and leave out tabs with no real content. The default tab is the reader's main job and need not be the first: mark it with `aria-selected="true"` and leave its panel without `hidden`.
- Tabs link to each other with in-page anchors; a link into a hidden tab opens it (the reader script does this).
- Split into separate artifacts when audience, occasion or access differs. Preserve the user's scope; propose a split instead of expanding silently.

## Shared references

| File | Use it for |
|---|---|
| `references/skeletons.md` | section skeletons for README, runbook, install guide, API and CLI reference, RFC, ADR, postmortem, each mapped to a type |
| `references/components.md` | building blocks: In one minute, as-of and What changed, IDs, open questions, decisions, evidence and citations, privacy, pending notices, success checks, failure tables; the scripts |
| `references/writing.md` | readability by level: document, section, paragraph, sentence, clause, word; content protection |
| `references/ubiquitous-language.md` | choosing, defining and keeping terms; the glossary as the single source |
| `references/linking.md` | what becomes a link, anchors, cross-tab links, permalinks, `scripts/autolink.py` |
| `references/diagrams.md` | captions, legends, size limits, which diagram per type, mermaid pitfalls |
| `references/reader-page.md` | the HTML page: shell, markup contract, reader features, artifact limits, how to check |
| `references/quality-gates.md` | well written, correct, optimized: who checks, finding format, pass and stop rules, per type |
| `references/source-isolation.md` | separate audiences with separate access in one request |

Templates: `assets/templates/shell.html` (base page), one worked example per type in `assets/templates/<type>.html`, `explanation-plain.html` (the plain variant: story panels and counted marks; the technical strip reuses its CSS with code-path panels), and `multi-type.html` (four tabs on one sample product). Reader: `assets/reader/reader.js` and `reader.css`.

Reading order for a new artifact: this file, then the type file of each part, then `skeletons.md` if the document has a known genre and no genre skill covers it, then `components.md`, `writing.md` and `ubiquitous-language.md` while writing, then `reader-page.md`, `linking.md` and `diagrams.md` when building a page, and `quality-gates.md` before handoff.

## Produce

1. Write the reader, the use and each part's type. Write the answer of the artifact in one sentence; if you cannot, there is a content gap: ask.
2. Gather sources. Every number and claim needs one; `components.md` says what to do with a claim that has none.
3. Fill the type skeleton (or the genre skill's content contract) with the components it calls for. Build the glossary first; it feeds popovers, search and links.
4. Write with `writing.md` and `ubiquitous-language.md`, then run a style pass if one is available to you (for example a `humanize` skill). Use the scored `humanize-heavy` workflow only when explicitly requested or required by the calling workflow; if unavailable, report the scored check as not run. Do not run a prose style pass on code, data or visuals.
5. When consolidating documents into a handbook, inventory all source figures and interactive reading aids. Render every required diagram in the delivered medium; preserve glossary and requirement popovers, figure controls, navigation, keyboard and touch access. Check actual interactions on the final built file. Source notation, screenshots of markup and link checks cannot establish interactive behavior.
6. For a page, follow the build steps in `reader-page.md`: write a lean source with the reader markers empty, build it with `scripts/build_page.py --autolink`, check it, and look at it once in light, dark and phone width. The build runs `scripts/mermaid_gate.py` on every mermaid figure, parses each one in a headless browser when `mermaid.min.js` is available, and fails on a parse error or a broken type line, theme, size, label or legend rule of `diagrams.md`; fix the figure, do not ship around it. Build with `--contrast` before publishing, then run `scripts/publish_check.py` on the built file: it refuses a page with no reader, no gate stamp or a failed gate. For an org chart or any wide tree, follow the overview-then-areas pattern in `diagrams.md`. For hand-drawn SVG labels, run `scripts/svg_gate.py` and inspect the actual rendering; its width estimate is not a visual measurement.

7. A page set built by your own generator (several pages, a series, a rebuild loop) still goes through this skill. The generator calls `build_page.py` per page and exits on its failure, keeps every shared fact in one source file that each page reads at build time, and ends with `publish_check.py` on every built page. Run `scripts/check_build_script.py` on the build script; it fails on a gate piped into `tail` without `pipefail`, on `|| true` after a gate, and on a build with no publish check. Add the checks of the other skills you use (style checker, genre checker) to the same script, so a rebuild cannot drop them.
8. After publishing, open the live page in the real host and check one figure, one popover and one link there. A local render does not prove the published page.

Use a medium skill when one fits (slides, sheets, PDF, images) and an iterative research skill for evidence gaps, by name, when your layers have them.

## Verify

Run the three gates in `quality-gates.md` sized to the stakes: a cold reader with an answer key for "well written", an adversarial check of every claim against its source for "correct", and "does each part need to exist" for "optimized". For consequential prose, map each claim to its evidence before handoff, including claims of absence, resolution, cause and commitment; test an alternate scenario consistent with the facts to catch unsupported universal claims. State limits and unverified items plainly. Respect access and permissions for sources and outputs.

## Handoff

In chat, one line per artifact in the user's language: audience, intended use with a verb, and type (or the type of each tab). Example: `Audience: new operators · Use: produce a quote · Type: How-to guide`. Keep this line out of the artifact and out of strict machine-readable output.
