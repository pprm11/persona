import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_page  # noqa: E402
import check_spine  # noqa: E402


def run(main, argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(argv)
    return code, out.getvalue()


class CheckPageTests(unittest.TestCase):
    def write(self, folder, name, text):
        path = Path(folder) / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def test_clean_page_passes(self):
        with tempfile.TemporaryDirectory() as d:
            page = self.write(d, "ok.html", "<h1>Handover rules</h1><p>52% of transfers were due (700 read, 13 to 19 Dec).</p>"
                              "<figure><svg></svg></figure>")
            code, out = run(check_page.main, [page, "--min-diagrams", "1", "--strict"])
            self.assertEqual(0, code, out)

    def test_each_hard_pattern_fails(self):
        cases = {
            "work file": "<p>The table is 28-rule-trace.csv.</p>",
            "local path": "<p>See C:\\Users\\someone\\notes</p>",
            "process": "<p>The claim was voted by the council in round 2.</p>",
            "model": "<p>Opus reviewed this.</p>",
            "history": "<h2>What changed in revision 3</h2>",
            "first person": "<p>I ran it on the database.</p>",
        }
        with tempfile.TemporaryDirectory() as d:
            for label, body in cases.items():
                with self.subTest(label=label):
                    code, out = run(check_page.main, [self.write(d, "p.html", body)])
                    self.assertEqual(1, code, out)
                    self.assertIn("hard", out)

    def test_links_and_code_are_not_reader_text(self):
        with tempfile.TemporaryDirectory() as d:
            page = self.write(d, "p.html", '<a href="https://example.com/a/README.md">the guide</a>'
                              "<pre>BR-12 round 3</pre>")
            code, out = run(check_page.main, [page, "--strict"])
            self.assertEqual(0, code, out)

    def test_soft_findings_need_strict(self):
        with tempfile.TemporaryDirectory() as d:
            page = self.write(d, "p.html", "<p>BR3 says 52%. AC7 repeats 52%.</p>")
            self.assertEqual(0, run(check_page.main, [page])[0])
            code, out = run(check_page.main, [page, "--strict"])
            self.assertEqual(1, code)
            self.assertIn("internal codes", out)
            self.assertIn("52% x2", out)
            self.assertEqual(0, run(check_page.main, [page, "--strict", "--allow-code", "BR3", "AC7",
                                                       "--number-repeats", "2"])[0])

    def test_terms_file_extends_lists(self):
        with tempfile.TemporaryDirectory() as d:
            terms = self.write(d, "t.json", json.dumps({"process": ["rodada"], "invented": ["the draw"]}))
            page = self.write(d, "p.html", "<p>Na segunda rodada, the draw mudou.</p>")
            code, out = run(check_page.main, [page, "--terms-file", terms])
            self.assertEqual(1, code)
            self.assertIn("rodada", out)
            self.assertIn("the draw", out)

    def test_markdown_diagram_and_size(self):
        with tempfile.TemporaryDirectory() as d:
            page = self.write(d, "p.md", "word " * 50 + "\n```mermaid\ngraph TD\nA-->B\n```\n")
            self.assertEqual(0, run(check_page.main, [page, "--min-diagrams", "1", "--strict"])[0])
            code, out = run(check_page.main, [page, "--max-words", "10", "--min-diagrams", "2", "--strict"])
            self.assertEqual(1, code)
            self.assertIn("size", out)
            self.assertIn("diagrams: 1", out)


class CheckSpineTests(unittest.TestCase):
    def test_missing_out_of_scope_and_orphan(self):
        with tempfile.TemporaryDirectory() as d:
            spine = Path(d) / "spine.txt"
            spine.write_text("# goals\nG1 hand over when due\nG1.1 detect a request\nG1.2 never hand over without a rule\n",
                             encoding="utf-8")
            good = Path(d) / "as-is.md"
            good.write_text("G1 today 52%. G1.1 met. G1.2 violated.\n", encoding="utf-8")
            partial = Path(d) / "market.md"
            partial.write_text("G1 and G1.1 compared.\n- n/a: G1.2: no market option changes it\nG7 extra\n",
                               encoding="utf-8")
            bad = Path(d) / "hla.md"
            bad.write_text("G1 only.\n", encoding="utf-8")
            self.assertEqual(0, run(check_spine.main, ["--spine", str(spine), str(good), str(partial)])[0])
            code, out = run(check_spine.main, ["--spine", str(spine), "--orphan-prefix", "G", str(partial)])
            self.assertEqual(1, code)
            self.assertIn("orphan   G7", out)
            code, out = run(check_spine.main, ["--spine", str(spine), str(bad)])
            self.assertEqual(1, code)
            self.assertIn("missing  G1.1", out)
            self.assertIn("1/3", out)


if __name__ == "__main__":
    unittest.main()
