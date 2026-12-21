"""Tests for scripts/publish_check.py and the gate stamp of build_page.py.
Run from the skill folder: python -I tests/test_publish_check.py"""
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import build_page  # noqa: E402
import publish_check  # noqa: E402

READER = "<script>\n// Reader: reading aids\n</script>"
OK = f'<head><meta name="reader-build" content="gates=pass"></head><body><p>x</p>{READER}</body>'


class StampTests(unittest.TestCase):
    def test_stamp_inserts_into_head(self):
        out = build_page.stamp_text("<html><head><title>T</title></head><body></body></html>", {"mermaid": "pass"})
        self.assertIn('<meta name="reader-build" content="gates=pass; mermaid=pass">', out)
        self.assertLess(out.index("reader-build"), out.index("</head>"))

    def test_stamp_replaces_old_stamp(self):
        once = build_page.stamp_text("<head></head>", {"mermaid": "fail"})
        twice = build_page.stamp_text(once, {"mermaid": "pass"})
        self.assertEqual(twice.count("reader-build"), 1)
        self.assertIn("gates=pass", twice)

    def test_stamp_without_head_goes_first(self):
        out = build_page.stamp_text("<p>x</p>", {"autolink": "fail"})
        self.assertTrue(out.startswith('<meta name="reader-build" content="gates=fail; autolink=fail">'))


class PublishCheckTests(unittest.TestCase):
    def check(self, text):
        return publish_check.problems(text)

    def test_good_page_passes(self):
        self.assertEqual(self.check(OK), [])

    def test_missing_reader_fails(self):
        self.assertTrue(any("reader" in p for p in self.check(OK.replace("Reader: reading aids", ""))))

    def test_missing_stamp_fails(self):
        page = OK.replace('<meta name="reader-build" content="gates=pass">', "")
        self.assertTrue(any("build_page" in p for p in self.check(page)))

    def test_failed_gate_fails(self):
        page = OK.replace("gates=pass", "gates=fail; mermaid=fail")
        self.assertTrue(any("mermaid=fail" in p for p in self.check(page)))

    def test_mermaid_source_in_code_block_fails(self):
        page = OK.replace("<p>x</p>", "<pre><code>flowchart LR\n  a --> b</code></pre>")
        self.assertTrue(any("source" in p for p in self.check(page)))

    def test_mermaid_figure_itself_is_fine(self):
        page = OK.replace("<p>x</p>", '<pre class="mermaid">flowchart LR\n  a --> b</pre>')
        self.assertEqual(self.check(page), [])

    def test_main_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = pathlib.Path(tmp) / "good.html"
            bad = pathlib.Path(tmp) / "bad.html"
            good.write_text(OK, encoding="utf-8")
            bad.write_text("<p>no build</p>", encoding="utf-8")
            self.assertEqual(publish_check.main([str(good)]), 0)
            self.assertEqual(publish_check.main([str(good), str(bad)]), 1)


class BuildWritesStampTests(unittest.TestCase):
    def test_plain_build_stamps_pass(self):
        lean = ("<title>T</title><style>/* reader.css */\n/* /reader.css */</style>"
                "<p>Hi</p><script>// reader.js\n// /reader.js\n</script>")
        with tempfile.TemporaryDirectory() as tmp:
            src = pathlib.Path(tmp) / "lean.html"
            out = pathlib.Path(tmp) / "out.html"
            src.write_text(lean, encoding="utf-8")
            self.assertEqual(build_page.main([str(src), "-o", str(out)]), 0)
            self.assertIn("gates=pass", out.read_text(encoding="utf-8"))
            self.assertEqual(publish_check.problems(out.read_text(encoding="utf-8")), [])


if __name__ == "__main__":
    unittest.main()
