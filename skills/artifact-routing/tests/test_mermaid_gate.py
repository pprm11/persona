import importlib.util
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


def page(body, caption="<p><strong>Figure: Teams.</strong> Legend: dark box is a lead, light box a team.</p>"):
    src = f"{INIT}\nflowchart TB\naccTitle: Teams\naccDescr: Who leads which team.\n{body}\n{CLASSES}"
    return f"<main>{caption}<div class=\"diagram\"><pre class=\"mermaid\">{src}</pre></div></main>"


def blocking(found):
    return [f.text for f in found if f.level == "block"]


class MermaidGateTest(unittest.TestCase):
    def test_edge_label_theme_variables(self):
        bad = page('A -- yes --> B').replace(INIT, '%%{init: {"themeVariables": {"lineColor": "#000"}}}%%')
        self.assertTrue(any('textColor' in t and 'edgeLabelBackground' in t for t in blocking(gate.check(bad))))
        good_init = '%%{init: {"themeVariables": {"textColor": "#0A0A0A", "edgeLabelBackground": "#FBF9F6"}}}%%'
        for edge in ('A -- yes --> B', 'A -->|yes| B'):
            self.assertFalse(blocking(gate.check(page(edge).replace(INIT, good_init))))
        self.assertTrue(any('textColor' in t for t in blocking(gate.check(page('A -->|yes| B').replace(INIT, '')))))
        self.assertFalse(blocking(gate.check(page('A --> B').replace(INIT, ''))))

    def test_state_transition_color_and_sequence_exclusion(self):
        init = '%%{init: {"themeVariables": {"textColor": "#0A0A0A", "edgeLabelBackground": "#FBF9F6"}}}%%'
        state = init + '\nstateDiagram-v2\naccTitle: State\naccDescr: State\nA --> B: ready'
        self.assertTrue(any('transitionLabelColor' in t for t in blocking(gate.check_block(1, state, 'caption'))))
        state = state.replace('"edgeLabelBackground": "#FBF9F6"', '"edgeLabelBackground": "#FBF9F6", "transitionLabelColor": "#0A0A0A"')
        self.assertFalse(blocking(gate.check_block(1, state, 'caption')))
        self.assertFalse(blocking(gate.check_block(1, 'sequenceDiagram\nA->>B: hello', 'caption')))

    def test_accessibility_before_type_warns(self):
        src = 'accTitle: Title\naccDescr: Description\nflowchart TB\nA --> B'
        self.assertTrue(any(f.level == 'warn' and 'No diagram type detected' in f.text for f in gate.check_block(1, src, 'caption')))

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
