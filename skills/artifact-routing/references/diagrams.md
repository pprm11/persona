# Diagrams

A diagram earns its place when it shows a relationship that prose or a table shows worse: flow, structure, sequence, state. If a table says it, use the table. One diagram answers one question.

## Which diagram for which type

| Type | Use | Avoid |
|---|---|---|
| Tutorial | A small flowchart or screenshot of the state the learner should see after a step | A full architecture before the learner has built anything |
| How-to | A decision flowchart for branches ("which path applies"), a sequence of steps across tools | Diagrams that explain why instead of what to do |
| Reference | Structure diagrams (components, data model, state machine) with every element labeled and tied to a dated source | Decorative layouts, any edge not found in the source of truth |
| Explanation | Sequence diagrams for causality, flowcharts for tradeoffs, one picture per claim. For non-technical readers, a strip of two to four drawn panels with one caption each (`explanation-plain.md`) | A diagram that lists settings while claiming to explain a cause |

## Rules for each diagram

- **Caption line first.** A paragraph right before the diagram: `**Figure: <short title>.** <what it shows and where to look> (Legend: <color or shape> is <role>, ...)`. The page reads the bold part as the figure title for the figure index and the full-screen view. A how-to may phrase it as the question the figure answers.
- **Only facts from the text.** Same participants, edges, directions and groups. Redrawing must not add or drop a claim. Every node can be found in the page's text or source.
- **Legend, not color alone.** Each role differs by shape or border style as well as color, so it survives grayscale and color blindness. The legend names every class used.
- **`classDef` per role** (service, database, person, external system, new, old). Use mid-tone fills and a strong stroke, set the text color explicitly, and check that text on its block reads at 4.5:1. Light text on light blocks is the usual failure.
- **Direction.** TB for chains and layers, LR only with up to 4 levels. Choose the one that gives the shortest edges. Measure both.
- **Splitting.** A diagram whose edges cross the whole figure becomes two, for example what passes through a component and what passes around it. A subgraph only where the text already groups.
- **Size limits.** Up to 14 nodes and 3 subgraphs per figure. Rendered width up to 1,250 px and height up to 1,400 px. Larger shrinks to unreadable text on an empty background. Beyond the limits, split.
- **Labels.** Up to 26 characters per line and 2 lines per node, up to 16 characters per edge. Break with `<br/>`. Shortening labels gains about 20 percent of width, the rest comes from structure.
- **Tight layout.** Start flowcharts with `%%{init: {"theme": "base", "flowchart": {"nodeSpacing": 22, "rankSpacing": 30, "padding": 6, "diagramPadding": 4}}}%%`.
- **First line.** The diagram type (`flowchart LR`, `sequenceDiagram`) is the first line, after only the init directive, front matter and comments. `accTitle:` and `accDescr:` come after it. Before it, Mermaid 11 reports no diagram type and the page shows the raw source. The static gate blocks this.
- **Theme.** Every figure fixes a light theme, because the reader draws it on a light canvas in both page themes: `"theme": "base"` (or `neutral`, `default`, `forest`) in the init directive or in front matter. A dark host theme otherwise draws near-white text. Setting text colors in `themeVariables` alone is not enough: node and cluster fills stay dark. `mindmap`, `timeline` and `gitGraph` use `neutral`, because `base` reads at about 4:1 there. The static gate blocks a figure without a light theme.
- **Contrast.** Every label reads at 4.5:1 or more against what is painted behind it. The static gate checks the pairs the source declares (`classDef` and `style` `fill` and `color`, and for state diagrams `textColor` on `edgeLabelBackground`, hex only). `build_page.py --contrast` measures every rendered label in a browser.
- **Sequence diagrams** start with `autonumber`, so the text can cite "step 4". Add a numbered step list under complex ones.
- **IDs and terms in labels.** Keep stable IDs and glossary terms in node labels (`R12`, `Router`), so the page can attach the definition on hover.

## Org charts and other wide trees

An org chart fails the size limits first: one lead with ten reports is one rank of ten boxes. A first version of a company map drew 19 nodes in one top-down figure, about 3,400 px wide, and every label shrank below reading size.

- **Overview, then one figure per area.** The overview shows leadership and the areas with their leads, collapsed. Each area gets its own figure. Show a count on a collapsed box ("6 squads") so the reader sees the size of what is hidden. Draw every view from one table of people and teams, so the views do not drift ([Creately](https://creately.com/blog/hr-planning/how-to-make-a-large-org-chart-readable/)).
- **Stack wide spans.** More than about five reports under one box: turn that figure to `flowchart LR`, so the reports stack in a column, or chain them inside a subgraph with invisible links (`A ~~~ B`). Commercial org chart tools do the same with a compact layout that stacks lower levels under their parent ([Plumsail](https://plumsail.com/docs/orgchart/v1.x/configuration-wizard/layout-chart.html)). A `direction` inside a subgraph is ignored when its nodes link outside it ([mermaid flowchart syntax](https://mermaid.js.org/syntax/flowchart.html)).
- **A box holds a name and a role.** Line 1 is the team or the person, line 2 the lead or the title. Member lists, dates and sources go in a table next to the figure.
- **Line style carries the kind of link.** Solid for a stated reporting line, dashed for dotted-line, matrix or inferred links, and the caption legend says which is which ([Lucidchart](https://lucid.co/lucidchart/organizational-chart)). An open or unknown seat gets a dashed border and the word "open" or "unknown" in the label.
- **Color by area, never alone.** One `classDef` per area, plus a border or shape difference and the area name in the subgraph title or the legend. Text on a block reads at 4.5:1 and a block border at 3:1 against the page ([WCAG 1.4.11](https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast.html)).
- **Icons are optional.** When a page uses them, take one MIT, ISC or Apache icon set (Lucide, Tabler, Phosphor, Material Symbols) and keep its license notice. Mermaid labels cannot hold inline SVG, so icons go in the tables and cards around the figure, not inside nodes.
- **Brand palette.** When the reader's organization has a visual standard, the local policy of this skill names it. Use its colors in the `classDef` lines and still check the contrast of each pair.
- **The text version is required.** An org chart is a complex graphic: the same reporting lines must be in a table or nested list on the page ([UC Berkeley DAP](https://dap.berkeley.edu/node/138)).

## Hand-drawn SVG figures

Use mermaid when it can draw the figure. When a figure is hand-written `<svg>` with `<text>`, labels do not wrap and nothing warns when one runs past its box. A published tutorial shipped three such figures with labels wider than their boxes, because nobody looked at the render.

- Budget each label before drawing. A monospace glyph is about 0.62 em, so at 11 px a label of N characters needs about 6.8 × N px plus 8 px of padding. A 560 px box holds about 80 characters at 11 px.
- A longer label becomes two lines (raise the box 14 px per line) or a shorter label. Never go below 11 px.
- A label beside an arrow or outside every box counts against the viewBox width.
- Run `python -I scripts/svg_gate.py PAGE.html` before publishing. It estimates each label's width and lists every overflow of its box or the viewBox. Treat the list as blocking.
- Look at the render once with real glyphs. Serve the file with `<meta charset="utf-8">`, because without it the preview shows broken accents that the published page does not have.

## Accessibility

- Add `accTitle:` and `accDescr:` (or `accDescr { ... }`) after the diagram-type line. They produce the SVG title and description for screen readers; placing them before the type can prevent Mermaid 11 from detecting it.
- For a complex figure add a text version in a collapsed `<details>` under the caption: nodes and edges as a short list or small table. Keep it in the same source block, so it goes stale together with the diagram.
- Do not rely on hover for meaning. A node's meaning lives in its label and the text version, and the popover only repeats it.

## Measure and validate

0. `python -I scripts/mermaid_gate.py PAGE.html` checks without a browser: the type line, theme and declared colors, node and subgraph count, label length and lines, reserved ids, caption, legend, `classDef`, and an estimated width and height from the layout ranks. `build_page.py` runs it on every build and exits 1 on a blocking finding. The estimate can miss a figure that is still too wide, so steps 1 to 4 stay.
   `build_page.py` then parses every figure with Mermaid in a headless browser and fails on a parse error. With `--contrast` it also renders each figure under a dark host theme on a white page and fails on a label under 4.5:1. `python -I scripts/mermaid_render.py PAGE.html [--background '#FBF9F6']` runs the same check alone. It needs Chrome or Edge (`CHROME_PATH` overrides) and `mermaid.min.js` 11.4.1: set `MERMAID_JS` to its path, taken from `npm install` in a copy of `scripts/mermaid`. When either is missing, the build prints `parse check NOT run`; with `--contrast` it fails. Do not publish a page on a `NOT run` line without running step 3.
1. `python -I scripts/mermaid/extract.py <files>` (Markdown or the built HTML page) writes `diagrams.json` to the current working directory. Copy `measure.html` and `search.js` there before serving it; do not write into the installed skill directory.
2. Serve that working directory (`python -m http.server`), open `measure.html`, run `await measure({tight: true})` for width and height of each block. Run `await best(1000, 1300)` for the best direction per flowchart.
3. Parse check without a browser (the fallback for step 0): Copy `package.json` and `check.mjs` to a working directory, install its dependencies there, then run `node check.mjs <files>`. All blocks must pass, and a file with zero blocks is a warning to read.
4. Look at each figure in the final page at about 1,000 px wide and at 400 px, in light and dark.

## Mermaid gotchas

- No node with id `end` or `in`. Use `endNode` or `input`.
- No semicolon inside a sequence message, it ends the statement.
- Legend and arrow type agree: dashed arrows in the legend are dashed in the source.
- Background `box` colors in sequence diagrams need `rgb()` or `rgba()`, hex reads as a comment.
- The host renders with a strict security level. `click`, `href`, `callback` and tooltip directives inside the diagram are ignored. Do not rely on them. Put links in the text, and let the page script work on the rendered SVG.
- Render with the host's mermaid version. Internal class and id names (`g.node`, `flowchart-<id>-<n>`, `LS-`/`LE-` edge classes) change between versions, so scripts must tolerate a miss.
- Never set a font on diagram labels, in the init line or in CSS. The host renders mermaid with the page font and sizes each label box once, with that font as it is at that moment. A probe page on 2026-12-07 measured it: labels drawn in the page font fit their boxes (0 of 21 too wide); the same labels forced to Arial were cut off (2 of 7 per figure), and the init `fontFamily` was not used for the labels. A web font that arrives after the render is wider than its box, so `reader.css` lets labels overflow instead of cutting them, and an init `padding` of 16 leaves room. `mermaid_gate.py` warns on any `fontFamily`.
- Mermaid reads theme colors as hex, not CSS variables. Fixed `classDef` hexes are safer than variables, and they must read in both themes.
- Diagrams render natively from `<pre class="mermaid">`. In a Markdown source, a fenced block is copied into that element by hand when you build the page.

## What the page does with a figure

The reader script (see the reader-page reference) wraps each `.diagram`:

| Feature | Behavior |
|---|---|
| Figure bar | `Figure N · caption`, from the caption line |
| Expand | Full-screen view with wheel and button zoom, drag to pan, double-click to open, Esc to close, focus returns to the opener |
| Copy link | Copies a link to `#figure-N`. The number follows document order, so inserting a diagram renumbers later links |
| Node popover | A node whose label holds an ID or glossary term shows the same popover as the text, on hover, focus or tap. Click or Enter goes to the definition |
| Edge highlight | Hovering a flowchart node highlights its edges and dims the rest. The dimming respects reduced motion |
| Figure index | A collapsed "Figures" entry in the contents lists every figure with its caption |
| Small-text hint | When the rendered width falls under 65 percent of the drawn width, a notice reads "Text is small: expand to read" |

Design for it. A caption line that is missing breaks the bar and the index. A label that mixes two IDs gets one popover. A diagram wider than the limits triggers the hint, which is a sign to split, not to ignore.

## Dependencies

The browser check (`scripts/mermaid_render.py`) needs a Chromium browser and `mermaid.min.js` from the `mermaid` package. The optional Node parser in `scripts/mermaid/check.mjs` requires Node.js and the `jsdom` and `mermaid` packages declared in the adjacent `package.json`. Install them in an isolated local copy when needed. `measure.html` loads Mermaid from a CDN and requires network access and a browser; verify access and third-party terms before use. The Python extraction and other page checks do not require these packages.
