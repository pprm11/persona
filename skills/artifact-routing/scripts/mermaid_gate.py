"""Static gate for mermaid figures: the limits of references/diagrams.md, checked without a browser.

    python -I mermaid_gate.py PAGE.html|PAGE.md ...   -> prints findings, exit 1 when any is blocking

Flowcharts get every check. Every kind gets the type line, light theme, accessibility, caption and declared
color checks. Parsing and rendered contrast are in mermaid_render.py.
The width and height are estimates from the layout ranks (longest path from the sources), not a render:
a figure that passes can still be too wide, and the measure step in diagrams.md stays the final word.
"""
import html
import re
import sys
import textwrap
from collections import defaultdict

PRE = re.compile(r"""<pre\b[^>]*\bclass\s*=\s*(?:"[^"]*\bmermaid\b[^"]*"|'[^']*\bmermaid\b[^']*')[^>]*>(.*?)</pre\s*>""",
                 re.S | re.I)
FENCE = re.compile(r"```mermaid\n(.*?)```", re.S)

MAX_NODES = 14
MAX_SUBGRAPHS = 3
MAX_WIDTH = 1250
MAX_HEIGHT = 1400
MAX_LINE = 26
MAX_LINES = 2
MAX_EDGE_LABEL = 16
MIN_CONTRAST = 4.5
CHAR_PX = 8.4          # mermaid default 16 px sans: average glyph width, rounded up
NODE_PAD = 34          # padding plus border inside a node box
LINE_PX = 24
NODE_GAP = 22          # nodeSpacing of the tight init line
RANK_GAP = 30          # rankSpacing of the tight init line
SUBGRAPH_PAD = 24

SHAPES = r'\[\[|\[\(|\(\(|\(\[|\[/|\[\\|\[|\(|\{\{|\{|>'
CLOSE = {"[[": "]]", "[(": ")]", "((": "))", "([": "])", "[/": "/]", "[\\": "\\]", "[": "]", "(": ")",
         "{{": "}}", "{": "}", ">": "]"}
NODE = re.compile(r'([A-Za-z_][\w-]*)\s*(' + SHAPES + r')')
# labeled forms ("-- yes -->", "-. maybe .->") first, or "--" alone would match and "yes" would become a node
ARROW = re.compile(r'\s*(?:--\s[^-]+?\s-->|-\.\s[^.]+?\s\.->|==\s[^=]+?\s==>|<?-\.+->?|<?=+>|<?-{2,}>?|~~~)\s*(?:\|([^|]*)\|)?\s*')
RESERVED = {"end", "in", "graph", "subgraph", "style", "class", "classDef", "click", "linkStyle", "direction"}


KINDS = re.compile(r"(?:flowchart(?:-elk)?|graph|sequenceDiagram|classDiagram(?:-v2)?|stateDiagram(?:-v2)?|erDiagram|"
                   r"journey|gantt|pie|mindmap|timeline|gitGraph|quadrantChart|requirementDiagram|zenuml|kanban|"
                   r"C4(?:Context|Container|Component|Dynamic|Deployment)|(?:sankey|xychart|block|packet|architecture)-beta)"
                   r"(?![\w-])")
HEX = r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-fA-F])"
FRONT_MATTER = re.compile(r"\A\s*---[ \t]*\n(.*?)\n[ \t]*---[ \t]*\n", re.S)
# themes that draw dark text on light shapes, so the figure does not follow a dark host
THEME = re.compile(r"[\"']?\btheme\b[\"']?\s*:\s*[\"']?([\w-]+)")
# config.theme of the front matter, as a nested block or an inline map
FRONT_THEME = re.compile(r"^config\s*:(?:[^\n]*\n(?:[ \t]+[^\n]*\n)*?[ \t]+|[ \t]*\{[^\n]*?)theme\s*:\s*[\"']?([\w-]+)", re.M)
LIGHT_THEMES = ("base", "neutral", "default", "forest")
INIT_BLOCK = re.compile(r"%%\{\s*init(?:ialize)?\s*:(.*?)\}%%", re.S | re.I)


class Finding:
    def __init__(self, fig, level, text):
        self.fig, self.level, self.text = fig, level, text

    def __str__(self):
        return f"figure {self.fig}: {self.level}: {self.text}"


def blocks(text, path=""):
    """(source, caption paragraph or '') per mermaid block, in document order."""
    text = text.replace("\r\n", "\n")
    out = []
    if path.lower().endswith((".md", ".markdown")):
        for m in FENCE.finditer(text):
            before = text[:m.start()].rstrip().rsplit("\n\n", 1)[-1]
            out.append((m.group(1), before))
        return out
    for m in PRE.finditer(text):
        before = text[max(0, m.start() - 1500):m.start()]
        paras = re.findall(r"<p\b[^>]*>(.*?)</p>", before, re.S)
        cap = paras[-1] if paras and re.search(r"(?i)<strong>\s*figur[ae]\s*:", paras[-1]) else ""
        out.append((html.unescape(m.group(1)), re.sub(r"<[^>]+>", "", cap)))
    return out


def take_label(line, i, opener):
    """Label text and the index after its closing bracket; quoted labels may hold brackets."""
    close = CLOSE[opener]
    j = i
    while j < len(line) and line[j] == " ":
        j += 1
    if j < len(line) and line[j] == '"':
        k = line.find('"', j + 1)
        if k == -1:
            return line[j + 1:], len(line)
        end = line.find(close, k)
        return line[j + 1:k], (end + len(close)) if end != -1 else len(line)
    end = line.find(close, j)
    if end == -1:
        return line[j:], len(line)
    return line[j:end], end + len(close)


def parse_flowchart(src):
    lines = [l.strip() for l in src.split("\n")]
    head = next((l for l in lines if l and not l.startswith("%%") and not l.startswith("acc")), "")
    m = re.match(r"(?:flowchart|graph)\s+(TB|TD|BT|RL|LR)\b", head)
    direction = (m.group(1) if m else "TB").replace("TD", "TB")
    nodes, edges, subgraphs, classes = {}, [], [], set()
    reserved, edge_labels = [], []
    dashed = False
    for l in lines:
        if not l or l.startswith("%%") or l == head or l == "end" or l.startswith(("accTitle", "accDescr", "}")):
            continue
        if l.startswith("subgraph"):
            sm = re.match(r'subgraph\s+([\w-]+)?\s*(?:\[\s*"?(.*?)"?\s*\])?', l)
            subgraphs.append((sm.group(1) or "", sm.group(2) or ""))
            continue
        if l.startswith("classDef"):
            classes.add(l.split()[1])
            continue
        if l.startswith(("class ", "style ", "linkStyle", "click ", "direction ")):
            continue
        if "-." in l:
            dashed = True
        parts = ARROW.split(l)
        # ARROW has one group, so split returns [side, label, side, label, side]
        sides, labels = parts[0::2], parts[1::2]
        edge_labels += [x for x in labels if x]
        for inline in re.findall(r'--\s([^-|]+?)\s-->|-\.\s([^.|]+?)\s\.->|==\s([^=|]+?)\s==>', l):
            edge_labels += [x for x in inline if x]
        groups = []
        for side in sides:
            side = side.strip()
            if not side:
                continue
            ids = []
            groups.append(ids)
            for part in [p.strip() for p in side.split("&")]:
                nm = NODE.match(part)
                if nm:
                    nid = nm.group(1)
                    label, _ = take_label(part, nm.end(), nm.group(2))
                    nodes[nid] = label
                else:
                    nid = re.match(r"([A-Za-z_][\w-]*)", part)
                    if not nid:
                        continue
                    nid = nid.group(1)
                    nodes.setdefault(nid, nid)
                nid = nid.split(":::")[0]
                if nid in RESERVED:
                    reserved.append(nid)
                ids.append(nid)
                if ":::" in part:
                    classes.add("inline")
        # "A --> B & C" links A to B and to C; it is not the chain A, B, C
        for left, right in zip(groups, groups[1:]):
            edges += [(a, b) for a in left for b in right]
    sub_ids = {s[0] for s in subgraphs}
    for sid in sub_ids:
        nodes.pop(sid, None)
    return dict(direction=direction, nodes=nodes, edges=[e for e in edges if e[0] not in sub_ids and e[1] not in sub_ids],
                sub_edges=[e for e in edges if e[0] in sub_ids or e[1] in sub_ids], subgraphs=subgraphs,
                classes=classes, reserved=reserved, edge_labels=edge_labels, dashed=dashed)


def label_lines(label):
    return [re.sub(r"<[^>]+>", "", x).strip() for x in re.split(r"<br\s*/?>|\\n", label)]


def node_box(label):
    ls = label_lines(label)
    return max(len(x) for x in ls) * CHAR_PX + NODE_PAD, len(ls) * LINE_PX + 20


def ranks(nodes, edges):
    succ = defaultdict(list)
    indeg = defaultdict(int)
    for a, b in edges:
        succ[a].append(b)
        indeg[b] += 1
    rank = {n: 0 for n in nodes}
    order = [n for n in nodes if indeg[n] == 0] or list(nodes)[:1]
    seen = set()
    while order:
        n = order.pop(0)
        if n in seen:
            continue
        seen.add(n)
        for s in succ[n]:
            rank[s] = max(rank.get(s, 0), rank[n] + 1)
            indeg[s] -= 1
            if indeg[s] <= 0:
                order.append(s)
    return rank


def estimate(fc):
    rank = ranks(fc["nodes"], fc["edges"])
    by_rank = defaultdict(list)
    for n, r in rank.items():
        by_rank[r].append(node_box(fc["nodes"].get(n, n)))
    across = max((sum(w for w, _ in v) + NODE_GAP * (len(v) - 1) for v in by_rank.values()), default=0)
    down = sum(max(h for _, h in v) for v in by_rank.values()) + RANK_GAP * max(0, len(by_rank) - 1)
    across_lr = max((sum(h for _, h in v) + NODE_GAP * (len(v) - 1) for v in by_rank.values()), default=0)
    down_lr = sum(max(w for w, _ in v) for v in by_rank.values()) + RANK_GAP * max(0, len(by_rank) - 1)
    pad = SUBGRAPH_PAD * 2 * min(len(fc["subgraphs"]), 3)
    if fc["direction"] in ("LR", "RL"):
        return down_lr + pad, across_lr + pad, max(len(v) for v in by_rank.values()) if by_rank else 0
    return across + pad, down + pad, max(len(v) for v in by_rank.values()) if by_rank else 0


def first_line(src):
    """The first line mermaid reads as the diagram: front matter, init directives, comments and blanks skipped."""
    src = INIT_BLOCK.sub("", FRONT_MATTER.sub("", textwrap.dedent(src).strip()))
    return next((line.strip() for line in src.splitlines() if line.strip() and not line.strip().startswith("%%")), "")


def theme_of(body):
    """The theme the figure fixes: an init directive wins over front matter. None when it fixes none."""
    named = [t for d in INIT_BLOCK.findall(body) for t in THEME.findall(d)]
    if not named:
        front = FRONT_MATTER.match(textwrap.dedent(body).strip() + "\n")
        named = FRONT_THEME.findall(front.group(1) + "\n") if front else []
    return named[-1] if named else None


def theme_variable(values, key):
    m = re.search(r"(?:[\"']" + key + r"[\"']|\b" + key + r"\b)\s*:\s*[\"']([^\"']+)[\"']", values)
    return m.group(1) if m else None


def contrast(a, b):
    """WCAG contrast ratio of two sRGB colors."""
    def luminance(color):
        channels = [c / 255 for c in color[:3]]
        r, g, b_ = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b_

    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def low_contrast(foreground, background):
    """The ratio of two hex colors when it is under the limit, else None."""
    rgb = []
    for color in (foreground, background):
        digits = color.lstrip("#")
        digits = "".join(c * 2 for c in digits) if len(digits) == 3 else digits
        rgb.append([int(digits[i:i + 2], 16) for i in (0, 2, 4)])
    ratio = contrast(*rgb)
    return ratio if ratio < MIN_CONTRAST else None


def color_findings(n, body, kind, values):
    """Text and background pairs that the source itself declares."""
    pairs = []
    styles = {}
    for keyword, name, style in re.findall(r"^\s*(classDef|style)\s+(\S+)\s+(.+)$", body, re.M):
        for key, value in re.findall(r"(?:^|,)\s*(fill|color)\s*:\s*([^,;\s]+)", style):
            styles.setdefault(f"{keyword} {name}", {})[key] = value  # the last declaration wins
    for name, style in styles.items():
        fill, color = style.get("fill", ""), style.get("color", "")
        if re.fullmatch(HEX, fill) and re.fullmatch(HEX, color):
            pairs.append((name, color, fill))
    text, back = theme_variable(values, "textColor"), theme_variable(values, "edgeLabelBackground")
    # only state diagrams paint their labels with textColor; flowchart edge labels use another variable
    if kind.startswith("statediagram") and text and back and re.fullmatch(HEX, text) and re.fullmatch(HEX, back):
        pairs.append(("transition label", text, back))
    found = []
    for name, color, fill in pairs:
        ratio = low_contrast(color, fill)
        if ratio:
            found.append(Finding(n, "block", f"{name}: {color} on {fill} reads at {ratio:.1f}:1, limit {MIN_CONTRAST}:1"))
    return found


def check_block(n, src, caption):
    found = []
    body = src.strip()
    without_init = INIT_BLOCK.sub("", body)
    head = first_line(body)
    kind = re.split(r"[\s;]", head, maxsplit=1)[0].lower()
    if not KINDS.match(head):
        found.append(Finding(n, "block", f"the first line must be the diagram type, found '{head[:30]}'; put accTitle: "
                                         "and accDescr: after it, or Mermaid shows the source instead of the figure"))
    if not re.search(r"^\s*accTitle\s*:", body, re.M) or not re.search(r"^\s*accDescr\b", body, re.M):
        found.append(Finding(n, "warn", "add accTitle: and accDescr: after the diagram type"))
    if not caption:
        found.append(Finding(n, "block", "no caption line before the figure: <p><strong>Figure: Title.</strong> ...</p>"))
    directives = INIT_BLOCK.findall(body)
    if theme_of(body) not in LIGHT_THEMES:
        found.append(Finding(n, "block", 'no light theme: start with %%{init: {"theme": "base"}}%%, '
                                         "or a dark host draws near-white text on the light canvas"))
    variables = re.search(r"[\"']?themeVariables[\"']?\s*:\s*\{([^{}]*)\}", "\n".join(directives))
    found += color_findings(n, body, kind, variables.group(1) if variables else "")
    if kind not in ("flowchart", "graph"):
        return found
    fc = parse_flowchart(body)
    nn, ns = len(fc["nodes"]), len(fc["subgraphs"])
    if re.search(r'"fontFamily"', body):
        found.append(Finding(n, "warn", "fontFamily in the init line: the host measures labels with the page font, "
                                        "so another font draws wider or narrower than its box. Remove it"))
    if "%%{init" not in body:
        found.append(Finding(n, "warn", "start with the tight init line from diagrams.md"))
    if nn > MAX_NODES:
        found.append(Finding(n, "block", f"{nn} nodes, limit {MAX_NODES}: split into an overview and one figure per group"))
    if ns > MAX_SUBGRAPHS:
        found.append(Finding(n, "block", f"{ns} subgraphs, limit {MAX_SUBGRAPHS}"))
    for nid in sorted(set(fc["reserved"])):
        found.append(Finding(n, "block", f"node id '{nid}' is reserved; rename it"))
    for nid, label in fc["nodes"].items():
        ls = label_lines(label)
        if len(ls) > MAX_LINES:
            found.append(Finding(n, "block", f"node {nid}: {len(ls)} lines, limit {MAX_LINES} (move lists to a table)"))
        long = [x for x in ls if len(x) > MAX_LINE]
        if long:
            found.append(Finding(n, "block", f"node {nid}: line of {len(long[0])} chars, limit {MAX_LINE}: '{long[0][:40]}'"))
    for lab in fc["edge_labels"]:
        if len(lab.strip()) > MAX_EDGE_LABEL:
            found.append(Finding(n, "warn", f"edge label of {len(lab.strip())} chars, limit {MAX_EDGE_LABEL}: '{lab.strip()[:30]}'"))
    if fc["sub_edges"]:
        found.append(Finding(n, "warn", "an edge ends on a subgraph; mermaid then places the group badly. Point it at a node"))
    if nn >= 6 and not fc["classes"]:
        found.append(Finding(n, "block", "no classDef: give each role a class (fill, stroke, text color) and name it in the legend"))
    legend = re.search(r"(?i)legend|legenda", caption or "")
    if (fc["dashed"] or len(fc["classes"]) > 1) and not legend:
        found.append(Finding(n, "block", "dashed edges or several classes but the caption has no 'Legend:' part"))
    w, h, widest = estimate(fc)
    if w > MAX_WIDTH:
        found.append(Finding(n, "block", f"estimated width {w:.0f} px, limit {MAX_WIDTH} ({widest} nodes side by side): "
                                         "turn the direction, shorten labels or split"))
    if h > MAX_HEIGHT:
        found.append(Finding(n, "block", f"estimated height {h:.0f} px, limit {MAX_HEIGHT}: split"))
    return found


def check(text, path=""):
    out = []
    for i, (src, cap) in enumerate(blocks(text, path), 1):
        out += check_block(i, src, cap)
    return out


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    code = 0
    for p in argv:
        with open(p, encoding="utf-8") as fh:
            found = check(fh.read(), p)
        for f in found:
            print(f"{p}: {f}")
        if any(f.level == "block" for f in found):
            code = 1
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
