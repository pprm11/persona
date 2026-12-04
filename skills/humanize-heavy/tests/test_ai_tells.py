import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "ai_tells.py"


def score(text, *args):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "t.txt"
        p.write_text(text, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), str(p), *args], capture_output=True, text=True,
                           encoding="utf-8", timeout=60)
    return r


def checks(result):
    data = json.loads(result.stdout)
    return data, {c["check"]: c["value"] for c in data["checks"]}


PT = ("Além disso, vale ressaltar que a solução é robusta, holística e primordial. Na segunda-feira o time "
      "pode-se reunir.\n\nO sistema guarda a mensagem no banco. Depois entrega ao agente, que responde.\n")
EN = ("Moreover, we leverage a seamless, robust, and pivotal tapestry. The well-known tool works.\n\n"
      "The system stores the message. Then it delivers it.\n")


class AiTellsLanguageTests(unittest.TestCase):
    def test_portuguese_is_detected_and_scored(self):
        data, v = checks(score(PT))
        self.assertEqual(data["lang"], "pt")
        self.assertGreaterEqual(v["formulaic_transitions"], 2)
        self.assertGreaterEqual(v["ai_lexicon"], 3)
        self.assertEqual(v["triad_rate"], 1)

    def test_portuguese_hyphen_is_spelling_not_a_tell(self):
        data, _ = checks(score(PT))
        self.assertEqual(data["banned_found"], [])

    def test_english_keeps_the_hyphenated_compound_ban(self):
        data, v = checks(score(EN))
        self.assertEqual(data["lang"], "en")
        self.assertIn("well-known", [b["context"] for b in data["banned_found"]])
        self.assertGreaterEqual(v["ai_lexicon"], 4)

    def test_portuguese_clause_after_comma_is_not_a_triad(self):
        _, v = checks(score("Mandei a mensagem, com saudação e assinatura no fim.\n"))
        self.assertEqual(v["triad_rate"], 0)

    def test_lang_flag_forces_and_validates(self):
        data, _ = checks(score(PT, "--lang", "en"))
        self.assertEqual(data["lang"], "en")
        self.assertNotEqual(score(PT, "--lang", "xx").returncode, 0)


if __name__ == "__main__":
    unittest.main()
