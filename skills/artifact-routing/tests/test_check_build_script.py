"""Tests for scripts/check_build_script.py. Run from the skill folder: python -I tests/test_check_build_script.py"""
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import check_build_script as cbs  # noqa: E402

# The build that shipped broken figures: set -e without pipefail, and the gate piped into tail.
MASKED = """set -e
for f in a b; do python -I mkpage.py $f.md p.html | tail -1; python -I build_page.py --autolink p.html -o p.built.html 2>&1 | tail -3; done
"""
GOOD = """set -euo pipefail
python -I build_page.py --autolink p.html -o p.built.html
python -I publish_check.py p.built.html
"""


class CheckBuildScriptTests(unittest.TestCase):
    def test_tail_without_pipefail_is_flagged(self):
        found = cbs.problems(MASKED, "build.sh")
        self.assertTrue(any("pipe" in f for f in found), found)

    def test_missing_publish_check_is_flagged(self):
        found = cbs.problems(MASKED, "build.sh")
        self.assertTrue(any("publish_check" in f for f in found), found)

    def test_good_script_passes(self):
        self.assertEqual(cbs.problems(GOOD, "build.sh"), [])

    def test_or_true_is_flagged_even_with_pipefail(self):
        text = "set -o pipefail\npython build_page.py p.html -o o.html || true\npython publish_check.py o.html\n"
        self.assertTrue(any("|| true" in f for f in cbs.problems(text, "build.sh")))

    def test_pipefail_makes_tail_safe(self):
        text = "set -eo pipefail\npython build_page.py p.html -o o.html | tail -3\npython publish_check.py o.html\n"
        self.assertEqual(cbs.problems(text, "build.sh"), [])

    def test_script_without_gates_is_ignored(self):
        self.assertEqual(cbs.problems("echo hi | tail -1\n", "other.sh"), [])

    def test_python_subprocess_without_check_is_flagged(self):
        text = "import subprocess\nsubprocess.run(['python', 'build_page.py', 'p.html', '-o', 'o.html'])\n"
        found = cbs.problems(text, "make.py")
        self.assertTrue(any("check=True" in f for f in found), found)

    def test_python_with_check_passes(self):
        text = ("import subprocess\nsubprocess.run(['python', 'build_page.py', 'p.html', '-o', 'o.html'], check=True)\n"
                "subprocess.run(['python', 'publish_check.py', 'o.html'], check=True)\n")
        self.assertEqual(cbs.problems(text, "make.py"), [])

    def test_main_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = pathlib.Path(tmp) / "build.sh"
            bad.write_text(MASKED, encoding="utf-8")
            good = pathlib.Path(tmp) / "ok.sh"
            good.write_text(GOOD, encoding="utf-8")
            self.assertEqual(cbs.main([str(good)]), 0)
            self.assertEqual(cbs.main([str(bad)]), 1)


if __name__ == "__main__":
    unittest.main()
