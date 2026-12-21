"""Tests for scripts/mermaid_render.py. The last class needs a browser and MERMAID_JS, and is skipped without them."""
import contextlib
import io
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

SKILL = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
import build_page  # noqa: E402
import mermaid_gate as gate  # noqa: E402
import mermaid_render as render  # noqa: E402

FIGURE = ('<p><strong>Figure: Flow.</strong> Two steps.</p><div class="diagram"><pre class="mermaid">'
          '%%{init: {"theme": "base"}}%%\nflowchart LR\naccTitle: T\naccDescr: D\nA --> B</pre></div>')
WHITE = [255, 255, 255]


def result(error=None, fg=(20, 20, 20, 1), bg=WHITE):
    return {"error": error, "texts": [] if error else [{"text": "yes", "fg": list(fg), "bg": bg}]}


class JudgeTest(unittest.TestCase):
    def test_contrast_ratio(self):
        self.assertAlmostEqual(gate.contrast((0, 0, 0), (255, 255, 255)), 21.0, places=1)
        self.assertAlmostEqual(gate.contrast((119, 119, 119), (255, 255, 255)), 4.48, places=2)

    def test_parse_error_blocks(self):
        found = render.judge([result(), result(error="No diagram type detected")])
        self.assertEqual([(f.fig, f.level) for f in found], [(2, "block")])
        self.assertIn("No diagram type detected", found[0].text)

    def test_low_contrast_blocks_only_when_asked(self):
        pale = [result(fg=(242, 242, 242, 1))]
        self.assertEqual(render.judge(pale), [])
        found = render.judge(pale, contrast_check=True)
        self.assertEqual(found[0].level, "block")
        self.assertIn("1.1:1", found[0].text)

    def test_translucent_text_is_blended_before_measuring(self):
        self.assertTrue(render.judge([result(fg=(0, 0, 0, 0.2))], contrast_check=True))


class BuildTest(unittest.TestCase):
    def build(self, *flags, figure=FIGURE, **patches):
        shell = (SKILL / "assets" / "templates" / "shell.html").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            src, out = pathlib.Path(tmp) / "p.html", pathlib.Path(tmp) / "o.html"
            src.write_text(shell.replace("</main>", figure + "</main>", 1), encoding="utf-8")
            log = io.StringIO()
            with mock.patch.multiple(render, **patches), contextlib.redirect_stderr(log):
                code = build_page.main([str(src), "-o", str(out), *flags])
            return code, log.getvalue()

    def tools(self, **result_args):
        return {"find_mermaid_js": lambda: "m.js", "find_browser": lambda: "chrome",
                "render": lambda sources, *a, **k: [result(**result_args) for _ in sources]}

    def test_parse_error_fails_the_build(self):
        code, log = self.build(**self.tools(error="Parse error on line 2"))
        self.assertEqual(code, 1)
        self.assertIn("Parse error on line 2", log)

    def test_contrast_flag_fails_the_build(self):
        tools = self.tools(fg=(242, 242, 242, 1))
        self.assertEqual(self.build(**tools)[0], 0)
        self.assertEqual(self.build("--contrast", **tools)[0], 1)

    def test_a_result_per_figure_is_required(self):
        code, log = self.build(**{**self.tools(), "render": lambda *a, **k: []})
        self.assertEqual(code, 1)
        self.assertIn("results", log)

    def test_missing_tools_are_reported_and_fail_only_with_the_flag(self):
        missing = {"find_mermaid_js": lambda: None}
        code, log = self.build(**missing)
        self.assertEqual(code, 0)
        self.assertIn("parse check NOT run", log)
        self.assertEqual(self.build("--contrast", **missing)[0], 1)

    def test_browser_failure_fails_the_build(self):
        def boom(*a, **k):
            raise render.RenderError("browser gave no result")

        code, log = self.build(**{**self.tools(), "render": boom})
        self.assertEqual(code, 1)
        self.assertIn("browser gave no result", log)


class HarnessTest(unittest.TestCase):
    def test_source_is_cleaned_the_way_the_host_cleans_it(self):
        self.assertEqual(render.host_source("\n    ---\n    title: T\n    ---\n    flowchart LR\n"),
                         "---\ntitle: T\n---\nflowchart LR")

    def test_browser_runs_offline_and_without_file_access(self):
        seen = {}

        def run(cmd, **kwargs):
            seen["cmd"], seen["page"] = cmd, pathlib.Path(cmd[-1].split("///", 1)[1]).read_text(encoding="utf-8")
            return mock.Mock(stdout='<pre id="result">[]</pre>', stderr="", returncode=0)

        with mock.patch.object(render.subprocess, "run", run):
            render.render([], __file__, "chrome")
        self.assertIn("default-src 'none'", seen["page"])
        self.assertNotIn("--allow-file-access-from-files", seen["cmd"])
        self.assertIn("--disable-background-networking", seen["cmd"])
        self.assertTrue(any(c.startswith("--proxy-server=") for c in seen["cmd"]))

    def test_a_browser_in_the_current_folder_is_ignored(self):
        with mock.patch.dict(render.os.environ, {"CHROME_PATH": ""}), \
                mock.patch.object(render.shutil, "which", lambda name: "./chrome.cmd"), \
                mock.patch.object(render.os.path, "isfile", lambda p: False):
            self.assertIsNone(render.find_browser())

    def test_a_wrong_tool_path_is_an_error_not_a_skip(self):
        for name, find in (("CHROME_PATH", render.find_browser), ("MERMAID_JS", render.find_mermaid_js)):
            with mock.patch.dict(render.os.environ, {name: "nowhere/file"}), self.assertRaises(render.RenderError):
                find()

    def test_cli_keeps_reporting_on_a_narrow_console(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = pathlib.Path(tmp) / "p.html"
            page.write_text(FIGURE, encoding="utf-8")
            raw = io.BytesIO()
            out = io.TextIOWrapper(raw, encoding="cp1252")
            with mock.patch.object(render, "check", lambda *a, **k: ([render.gate.Finding(1, "block", "\u2603")], None)), \
                    contextlib.redirect_stdout(out):
                self.assertEqual(render.main([str(page)]), 1)
            out.flush()
            self.assertIn(b"figure 1", raw.getvalue())


@unittest.skipUnless(render.find_mermaid_js() and render.find_browser(), "needs a browser and MERMAID_JS")
class RealRenderTest(unittest.TestCase):
    def run_one(self, source):
        got = render.render([source], render.find_mermaid_js(), render.find_browser())
        return render.judge(got, contrast_check=True)

    def test_acc_lines_before_the_type_do_not_parse(self):
        found = self.run_one("accTitle: T\naccDescr: D\nflowchart LR\nA --> B")
        self.assertTrue(found and "does not parse" in found[0].text, found)

    def test_host_dark_theme_on_light_page_fails_contrast(self):
        found = self.run_one("flowchart LR\nA -->|yes| B\nsubgraph g [Group]\nC\nend")
        self.assertTrue(any("contrast" in f.text for f in found), found)

    def test_theme_base_passes(self):
        source = ('%%{init: {"theme": "base"}}%%\nflowchart LR\nA["Start"] -->|yes| B{"Ok?"}\n'
                  'subgraph g [Group]\nC\nend\nB --> C')
        self.assertEqual([str(f) for f in self.run_one(source)], [])

    def test_indented_front_matter_parses_as_the_host_parses_it(self):
        self.assertEqual(self.run_one("\n    ---\n    config:\n      theme: base\n    ---\n    flowchart LR\n    A --> B\n"), [])

    def test_opacity_counts_against_contrast(self):
        source = '%%{init: {"theme": "base", "themeCSS": ".nodeLabel { opacity: 0.2; }"}}%%\nflowchart LR\nA["x"]'
        self.assertTrue(self.run_one(source))

    def test_invisible_label_fails_contrast(self):
        source = '%%{init: {"theme": "base", "themeCSS": ".nodeLabel { opacity: 0; }"}}%%\nflowchart LR\nA["x"]'
        self.assertTrue(self.run_one(source))

    def test_labels_with_markup_characters_come_back(self):
        source = '%%{init: {"theme": "base"}}%%\nsequenceDiagram\nA->>B: a </script> & b'
        self.assertEqual([str(f) for f in self.run_one(source)], [])

    def test_shipped_templates_read_on_the_canvas(self):
        for path in sorted((SKILL / "assets" / "templates").glob("*.html")):
            found, skipped = render.check(path.read_text(encoding="utf-8"), str(path))
            self.assertEqual(([str(f) for f in found], skipped), ([], None), path.name)

    def test_theme_base_state_and_sequence_pass(self):
        for source in ("stateDiagram-v2\nA --> B: ready", "sequenceDiagram\nautonumber\nA->>B: hello"):
            self.assertEqual([str(f) for f in self.run_one('%%{init: {"theme": "base"}}%%\n' + source)], [], source)


if __name__ == "__main__":
    unittest.main()
