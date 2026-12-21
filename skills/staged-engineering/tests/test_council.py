import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import council_size  # noqa: E402


def quota_command(payload):
    """A quota command that prints the given JSON, run without a shell."""
    return [sys.executable, "-I", "-c", f"print({json.dumps(json.dumps(payload))})"]


class SizingTests(unittest.TestCase):
    def plan(self, quotas, **config):
        return council_size.size_council(quotas, config)

    def test_each_tier(self):
        cases = [
            ([{"provider": "a", "remaining": 0.9}], "plenty", 3, "top", True),
            ([{"provider": "a", "remaining": 0.45}], "medium", 2, "top", False),
            ([{"provider": "a", "remaining": 0.2}], "low", 2, "mid", False),
            ([{"provider": "a", "remaining": 0.05}], "very low", 1, "mid", False),
        ]
        for quotas, tier, advisors, model, cold in cases:
            with self.subTest(tier=tier):
                plan = self.plan(quotas)
                self.assertEqual(tier, plan["tier"])
                self.assertEqual(advisors, sum(a["count"] for a in plan["advisors"]))
                self.assertTrue(all(a["model"] == model for a in plan["advisors"]))
                self.assertEqual(cold, plan["cold_read"] is not None)
                self.assertEqual(council_size.DETERMINISTIC_GATES, plan["deterministic_gates"])
                self.assertIsNotNone(plan["recheck"])

    def test_shares_are_not_summed_across_accounts(self):
        # 0.4 + 0.2 would sum to plenty; each account alone carries only its own tier.
        plan = self.plan([{"provider": "a", "remaining": 0.4}, {"provider": "b", "remaining": 0.2},
                          {"provider": "c", "remaining": 0.01}])
        self.assertEqual("medium", plan["tier"])
        seats = {(a["provider"], a["model"]): a["count"] for a in plan["advisors"]}
        self.assertEqual({("a", "top"): 2, ("b", "mid"): 1}, seats)
        self.assertIsNone(plan["cold_read"])
        self.assertEqual({"provider": "a", "model": "top"}, plan["recheck"])

    def test_nearly_exhausted_account_does_not_lift_the_tier(self):
        plan = self.plan([{"provider": "a", "remaining": 0.05}, {"provider": "b", "remaining": 0.58}])
        self.assertEqual("medium", plan["tier"])
        seats = {(x["provider"], x["model"]): x["count"] for x in plan["advisors"]}
        self.assertEqual({("b", "top"): 2, ("a", "mid"): 1}, seats)
        self.assertIsNone(plan["cold_read"])
        self.assertEqual("b", plan["recheck"]["provider"])

    def test_union_is_capped_and_shared_round_robin_by_headroom(self):
        plan = self.plan([{"provider": "a", "remaining": 0.35}, {"provider": "b", "remaining": 0.73}])
        self.assertEqual("plenty", plan["tier"])
        seats = {(x["provider"], x["model"]): x["count"] for x in plan["advisors"]}
        self.assertEqual({("b", "top"): 2, ("a", "top"): 1}, seats)
        self.assertEqual({"provider": "b", "model": "top"}, plan["cold_read"])
        self.assertEqual("b", plan["recheck"]["provider"])

    def test_spread_gives_each_usable_provider_an_advisor_when_possible(self):
        plan = self.plan([{"provider": "a", "remaining": 0.5}, {"provider": "b", "remaining": 0.45}])
        self.assertEqual({"a": 2, "b": 1}, {a["provider"]: a["count"] for a in plan["advisors"]})

    def test_no_usable_provider_keeps_the_deterministic_gates(self):
        plan = self.plan([{"provider": "a", "remaining": 0.0}])
        self.assertEqual("exhausted", plan["tier"])
        self.assertEqual([], plan["advisors"])
        self.assertIsNone(plan["recheck"])
        self.assertEqual(council_size.DETERMINISTIC_GATES, plan["deterministic_gates"])
        self.assertIn("deterministic", plan["note"])

    def test_thresholds_and_tiers_are_configurable(self):
        plan = self.plan([{"provider": "a", "remaining": 0.45}], thresholds={"plenty": 0.4})
        self.assertEqual("plenty", plan["tier"])
        tiers = {"plenty": {"advisors": 5, "model": "top", "cold_read": True}}
        plan = self.plan([{"provider": "a", "remaining": 0.9}], tiers=tiers)
        self.assertEqual(5, sum(a["count"] for a in plan["advisors"]))


class QuotaReadingTests(unittest.TestCase):
    def test_missing_command_uses_the_stated_default(self):
        plan = council_size.plan_from_config({})
        self.assertEqual(council_size.DEFAULT_TIER, plan["tier"])
        self.assertEqual("default", plan["quota_source"])
        self.assertIn("no quota command configured", plan["note"])
        self.assertEqual(council_size.DETERMINISTIC_GATES, plan["deterministic_gates"])

    def test_configured_default_tier(self):
        plan = council_size.plan_from_config({"council": {"default_tier": "low"}})
        self.assertEqual("low", plan["tier"])

    def test_command_output_is_read(self):
        payload = [{"provider": "a", "remaining": 0.9, "reset": "2026-12-21T00:00:00Z"}]
        plan = council_size.plan_from_config({"council": {"quota_command": quota_command(payload)}})
        self.assertEqual("command", plan["quota_source"])
        self.assertEqual("plenty", plan["tier"])
        self.assertEqual("2026-12-21T00:00:00Z", plan["quotas"][0]["reset"])

    def test_failing_or_invalid_command_falls_back(self):
        bad = [
            [sys.executable, "-I", "-c", "import sys; sys.exit(3)"],
            [sys.executable, "-I", "-c", "print('not json')"],
            quota_command([{"provider": "a"}]),
            quota_command([{"provider": "a", "remaining": 1.5}]),
            ["no-such-quota-command-xyz"],
        ]
        for command in bad:
            with self.subTest(command=command[-1]):
                plan = council_size.plan_from_config({"council": {"quota_command": command}})
                self.assertEqual("default", plan["quota_source"])
                self.assertEqual(council_size.DEFAULT_TIER, plan["tier"])
                self.assertIn("quota command failed", plan["note"])

    def test_cli_reads_config_file_and_prints_json(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = Path(d) / "council.json"
            cfg.write_text(json.dumps({"council": {"quota_command": quota_command(
                [{"provider": "a", "remaining": 0.2}])}}), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = council_size.main(["--config", str(cfg)])
            self.assertEqual(0, code)
            self.assertEqual("low", json.loads(out.getvalue())["tier"])
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = council_size.main(["--config", str(Path(d) / "missing.json")])
            self.assertEqual(0, code)
            self.assertEqual("default", json.loads(out.getvalue())["quota_source"])


class DocsTests(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[1]

    def test_council_reference_is_wired_in(self):
        self.assertIn("references/council.md", (self.ROOT / "SKILL.md").read_text(encoding="utf-8"))
        for name in ["loop.md", "quality-gates.md"]:
            self.assertIn("council.md", (self.ROOT / "references" / name).read_text(encoding="utf-8"), name)
        council = (self.ROOT / "references" / "council.md").read_text(encoding="utf-8").casefold()
        for term in ["quota_command", "majority", "read-only", "re-check", "default"]:
            self.assertIn(term, council, term)

    def test_skill_docs_name_tiers_not_models(self):
        for path in [self.ROOT / "SKILL.md", *sorted((self.ROOT / "references").glob("*.md"))]:
            text = path.read_text(encoding="utf-8")
            for model in ["Sonnet", "Opus", "Haiku", "Codex", "Claude", "GPT"]:
                with self.subTest(file=path.name, model=model):
                    self.assertNotIn(model, text)


if __name__ == "__main__":
    unittest.main()
