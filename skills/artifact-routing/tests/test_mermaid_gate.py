import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
SPEC = importlib.util.spec_from_file_location("mermaid_gate", SCRIPTS / "mermaid_gate.py")
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)

INIT = '%%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 30, "padding": 6, "diagramPadding": 4}}}%%'
CLASSES = ("classDef lead fill:#222222,stroke:#222222,color:#ffffff\n"
           "classDef team fill:#eeeeee,stroke:#666666,color:#222222\n")
BASE = '%%{init: {"theme": "base"}}%%'
EXPLICIT = ('%%{init: {"themeVariables": {"textColor": "#0A0A0A", "nodeTextColor": "#0A0A0A", '
            '"primaryTextColor": "#0A0A0A", "edgeLabelBackground": "#FBF9F6"}}}%%')


def page(body, caption="<p><strong>Figure: Teams.</strong> Legend: dark box is a lead, light box a team.</p>"):
    src = f"{INIT}\nflowchart TB\naccTitle: Teams\naccDescr: Who leads which team.\n{body}\n{CLASSES}"
    return f"<main>{caption}<div class=\"diagram\"><pre class=\"mermaid\">{src}</pre></div></main>"


def blocking(found):
    return [f.text for f in found if f.level == "block"]


class MermaidGateTest(unittest.TestCase):
    def test_edge_labels_need_theme_base_or_all_text_colors(self):
        old = '%%{init: {"themeVariables": {"textColor": "#0A0A0A", "edgeLabelBackground": "#FBF9F6"}}}%%'
        for edge in ('A -- yes --> B', 'A -->|yes| B'):
            self.assertTrue(any('theme' in t and 'base' in t for t in blocking(gate.check(page(edge).replace(INIT, old)))))
            self.assertTrue(any('base' in t for t in blocking(gate.check(page(edge).replace(INIT, '')))))
            for good in (BASE, EXPLICIT):
                self.assertFalse(blocking(gate.check(page(edge).replace(INIT, good))))
        self.assertFalse(blocking(gate.check(page('A --> B').replace(INIT, ''))))

    def test_state_and_sequence_labels(self):
        state = '\nstateDiagram-v2\naccTitle: State\naccDescr: State\nA --> B: ready'
        self.assertTrue(any('transitionLabelColor' in t for t in blocking(gate.check_block(1, EXPLICIT + state, 'caption'))))
        explicit = EXPLICIT.replace('"textColor"', '"transitionLabelColor": "#0A0A0A", "textColor"')
        self.assertFalse(blocking(gate.check_block(1, explicit + state, 'caption')))
        self.assertFalse(blocking(gate.check_block(1, BASE + state, 'caption')))
        sequence = 'sequenceDiagram\naccTitle: T\naccDescr: D\nA->>B: hello'
        for init in ('', EXPLICIT + '\n'):
            self.assertTrue(any('base' in t for t in blocking(gate.check_block(1, init + sequence, 'caption'))))
        self.assertFalse(blocking(gate.check_block(1, BASE + '\n' + sequence, 'caption')))

    def test_accessibility_before_type_blocks(self):
        src = INIT + '\naccTitle: Title\naccDescr: Description\nflowchart LR\nA --> B'
        texts = blocking(gate.check_block(1, src, 'caption'))
        self.assertTrue(any('first line must be the diagram type' in t for t in texts), texts)

    def test_type_line_may_follow_front_matter_init_and_comments(self):
        for head in ('---\ntitle: T\n---\n', '%% a comment\n\n', INIT + '\n%% note\n'):
            src = head + 'flowchart LR\naccTitle: T\naccDescr: D\nA --> B'
            self.assertFalse(blocking(gate.check_block(1, src, 'caption')), head)
        self.assertFalse(blocking(gate.check_block(1, 'erDiagram\naccTitle: T\naccDescr: D\nA ||--o{ B : has', 'caption')))
        self.assertTrue(blocking(gate.check_block(1, 'A --> B', 'caption')))

    def test_low_contrast_colors_block(self):
        html = page('A["CEO"]:::lead --> B["Team"]:::team').replace("color:#222222", "color:#dddddd")
        self.assertTrue(any("classDef team" in t and "4.5" in t for t in blocking(gate.check(html))))
        pale = '%%{init: {"theme": "base", "themeVariables": {"textColor": "#eeeeee", "edgeLabelBackground": "#FBF9F6"}}}%%'
        self.assertTrue(any("edge label" in t and "4.5" in t for t in blocking(gate.check(page('A -->|yes| B').replace(INIT, pale)))))

    def test_shipped_templates_pass(self):
        for path in sorted((SCRIPTS.parent / "assets" / "templates").glob("*.html")):
            self.assertEqual(blocking(gate.check(path.read_text(encoding="utf-8"), str(path))), [], path.name)

    def test_small_figure_with_legend_passes(self):
        html = page('A["CEO"]:::lead --> B["Engineering"]:::team\nA --> C["Sales"]:::team')
        self.assertEqual(gate.check(html), [])

    def test_too_many_nodes_blocks(self):
        body = "\n".join(f'R --> N{i}["Team {i}"]' for i in range(15))
        self.assertTrue(any("nodes, limit 14" in t for t in blocking(gate.check(page(body)))))

    def test_wide_rank_blocks_and_vertical_stack_passes(self):
        wide = "\n".join(f'R["Lead"] --> N{i}["Squad with a long name {i}"]' for i in range(8))
        self.assertTrue(any("estimated width" in t for t in blocking(gate.check(page(wide)))))
        flipped = page(wide).replace("flowchart TB", "flowchart LR")
        self.assertFalse(any("estimated width" in t for t in blocking(gate.check(flipped))))

    def test_long_label_line_and_three_lines_block(self):
        body = 'A["A label line that is far too long to read"] --> B["one<br/>two<br/>three"]'
        texts = blocking(gate.check(page(body)))
        self.assertTrue(any("limit 26" in t for t in texts))
        self.assertTrue(any("3 lines" in t for t in texts))

    def test_labeled_edge_text_is_not_a_node(self):
        fc = gate.parse_flowchart('flowchart TB\nA -- yes --> B\nA -. maybe .-> C')
        self.assertEqual(sorted(fc["nodes"]), ["A", "B", "C"])
        self.assertEqual(fc["edge_labels"], ["yes", "maybe"])

    def test_ampersand_fans_out(self):
        fc = gate.parse_flowchart("flowchart LR\nR --> A & B & C --> D")
        self.assertEqual(sorted(fc["edges"]), [("A", "D"), ("B", "D"), ("C", "D"), ("R", "A"), ("R", "B"), ("R", "C")])

    def test_font_family_in_init_warns(self):
        html = page('A["CEO"]:::lead --> B["Team"]:::team').replace('{"flowchart"', '{"themeVariables": {"fontFamily": "Geist"}, "flowchart"')
        self.assertTrue(any("fontFamily" in f.text and f.level == "warn" for f in gate.check(html)))

    def test_reader_lets_labels_overflow_and_sets_no_label_font(self):
        css = (SCRIPTS.parent / "assets" / "reader" / "reader.css").read_text(encoding="utf-8")
        self.assertIn(".diagram svg foreignObject { overflow: visible; }", css)
        self.assertNotRegex(css, r"\.diagram svg[^{]*\{[^}]*font-family")

    def test_reserved_id_blocks(self):
        self.assertTrue(any("reserved" in t for t in blocking(gate.check(page("A --> end")))))

    def test_missing_caption_and_legend_block(self):
        body = 'A["CEO"]:::lead -.-> B["Team"]:::team'
        self.assertTrue(any("no caption" in t for t in blocking(gate.check(page(body, caption="")))))
        no_legend = "<p><strong>Figure: Teams.</strong> Who leads what.</p>"
        self.assertTrue(any("Legend" in t for t in blocking(gate.check(page(body, caption=no_legend)))))

    def test_markdown_fence_is_checked(self):
        md = "**Figure: Flow.** Legend: none.\n\n```mermaid\nflowchart TB\n" + "\n".join(
            f"R --> N{i}" for i in range(16)) + "\n```\n"
        self.assertTrue(any("nodes" in t for t in blocking(gate.check(md, "doc.md"))))

    def test_script_runs_isolated_and_checks_declared_colors(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "p.html"
            src.write_text(page('A["CEO"]:::lead --> B["Team"]:::team'), encoding="utf-8")
            done = subprocess.run([sys.executable, "-I", str(SCRIPTS / "mermaid_gate.py"), str(src)],
                                  capture_output=True, text=True)
            self.assertEqual((done.returncode, done.stderr), (0, ""))

    def test_main_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            good, bad = Path(tmp) / "good.html", Path(tmp) / "bad.html"
            good.write_text(page('A["CEO"]:::lead --> B["Team"]:::team'), encoding="utf-8")
            bad.write_text(page("A --> end"), encoding="utf-8")
            self.assertEqual(gate.main([str(good)]), 0)
            self.assertEqual(gate.main([str(bad)]), 1)


class BuildRunsGateTest(unittest.TestCase):
    def test_build_fails_on_a_blocking_figure(self):
        sys.path.insert(0, str(SCRIPTS))
        import build_page
        lean = (Path(__file__).resolve().parent.parent / "assets" / "templates" / "shell.html").read_text(encoding="utf-8")
        figure = page("A --> end").split("<main>", 1)[1].rsplit("</main>", 1)[0]
        lean = lean.replace("</main>", figure + "</main>", 1)
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "p.html", Path(tmp) / "o.html"
            src.write_text(lean, encoding="utf-8")
            self.assertEqual(build_page.main([str(src), "-o", str(out)]), 1)
            self.assertTrue(out.exists())


if __name__ == "__main__":
    unittest.main()
