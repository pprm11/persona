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

    def test_file_name_linked_to_code_host_is_a_source(self):
        with tempfile.TemporaryDirectory() as d:
            ok_html = self.write(d, "a.html", '<p>See <a href="https://github.com/o/r/blob/abc123/docs/rules.md#L8">rules.md</a>.</p>')
            ok_md = self.write(d, "a.md", "See [rules.md](https://github.com/o/r/blob/abc123/docs/rules.md#L8).")
            self.assertEqual(0, run(check_page.main, [ok_html, ok_md])[0])
            for name, body in {
                "bare.html": "<p>See rules.md for details.</p>",
                "other-link.html": '<p>See <a href="https://example.com/rules.md">rules.md</a>.</p>',
                "mixed.html": '<p><a href="https://github.com/o/r/blob/abc/x.py">x.py</a> and 04-rules.md</p>',
                "relative.md": "See [rules.md](rules.md).",
            }.items():
                with self.subTest(name=name):
                    code, out = run(check_page.main, [self.write(d, name, body)])
                    self.assertEqual(1, code, out)

    def test_numbers_ignore_dates_and_ids_and_count_per_section(self):
        with tempfile.TemporaryDirectory() as d:
            dates = "<h2>A</h2><p>" + " ".join(f"{i}/12 and {i}/12/2026 and 2026-12-{i:02d}." for i in range(10, 16)) + "</p>"
            self.assertEqual(0, run(check_page.main, [self.write(d, "dates.html", dates), "--strict"])[0])
            ids = "<h2>A</h2><p>PR #2155, PR #2155, #2155, card HVEGNIA-1512 and HVEGNIA-1512 again.</p>"
            self.assertEqual(0, run(check_page.main, [self.write(d, "ids.html", ids), "--strict"])[0])
            two = "<h2>One</h2><p>52% of transfers.</p><h2>Two</h2><p>52% of transfers, measured on 13/12.</p>"
            self.assertEqual(0, run(check_page.main, [self.write(d, "sections.html", two), "--strict"])[0])
            one = "<h2>One</h2><p>52% here, 52% there.</p>"
            code, out = run(check_page.main, [self.write(d, "same.html", one), "--strict"])
            self.assertEqual(1, code)
            self.assertIn("within one section", out)
            md = "# One\n\n52% here.\n\n# Two\n\n52% there.\n"
            self.assertEqual(0, run(check_page.main, [self.write(d, "s.md", md), "--strict"])[0])
            md2 = "# One\n\n52% here and 52% there.\n"
            self.assertEqual(1, run(check_page.main, [self.write(d, "s2.md", md2), "--strict"])[0])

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

    def test_attribution_patterns_and_exceptions(self):
        failures = ["The owner's two goals", "Accepted by Maria", "At the request of Maria",
                    "decided by the team lead", "per Maria's request", "on Maria's request",
                    "Maria's decision", "as Maria asked", "set by Rui",
                    "Team decision, 20/12/2026", "Decision of the team", "Decision of 20/12",
                    "Decided on 20 December", "Agreed on in March", "Settled in March", "Settled on 20/12"]
        passes = ["Owner of this question: Maria", "Source: rule set by the regulator, <https://example.org/rule>",
                  "Approved design, 12 Mar", "the system's goals",
                  "As of 13 to 19 Dec, 52% of transfers were due.", "The decision of the court applies."]
        with tempfile.TemporaryDirectory() as d:
            for body in failures:
                with self.subTest(body=body):
                    page = self.write(d, "p.html", body)
                    code, out = run(check_page.main, [page])
                    self.assertEqual(1, code, out)
                    self.assertIn("hard  attribution", out)
            for body in passes:
                with self.subTest(body=body):
                    page = self.write(d, "p.html", body)
                    self.assertEqual(0, run(check_page.main, [page])[0], body)
            page = self.write(d, "p.html", "Accepted by Maria")
            self.assertEqual(0, run(check_page.main, [page, "--allow-term", "Accepted by Maria"])[0])

    def test_attribution_terms_file_regex(self):
        with tempfile.TemporaryDirectory() as d:
            terms = self.write(d, "t.json", json.dumps({"attribution": [
                r"re:Duas metas, do [A-Z][a-z]+", r"re:decidiu por [A-Z][a-z]+", r"re:decisão da equipe"]}))
            for body in ["Duas metas, do Rui", "decidiu por Rui", "decisão da equipe"]:
                page = self.write(d, "p.html", body)
                self.assertEqual(0, run(check_page.main, [page])[0])
                code, out = run(check_page.main, [page, "--terms-file", terms])
                self.assertEqual(1, code, out)
                self.assertIn("hard  attribution", out)

    def test_markdown_diagram_and_size(self):
        with tempfile.TemporaryDirectory() as d:
            page = self.write(d, "p.md", "word " * 50 + "\n```mermaid\ngraph TD\nA-->B\n```\n")
            self.assertEqual(0, run(check_page.main, [page, "--min-diagrams", "1", "--strict"])[0])
            code, out = run(check_page.main, [page, "--max-words", "10", "--min-diagrams", "2", "--strict"])
            self.assertEqual(1, code)
            self.assertIn("size", out)
            self.assertIn("diagrams: 1", out)

    def test_diagram_units_and_empty_figures(self):
        self.assertEqual(1, check_page.diagram_count('<figure><svg></svg></figure>'))
        self.assertEqual(0, check_page.diagram_count('<figure></figure><figure></figure>'))
        self.assertEqual(2, check_page.diagram_count('<svg></svg><figure><svg></svg></figure>'))

    def test_process_phrases_allow_terms_links_and_split_tags(self):
        with tempfile.TemporaryDirectory() as d:
            page = self.write(d, 'p.html', '<p>A blind judge sits in a seat beside a sorter and finalist.</p>')
            self.assertEqual(0, run(check_page.main, [page])[0])
            for body in ['written blind', '3 seats proposed', 'the judges', 'coun<strong>cil</strong>', 'Opus']:
                page = self.write(d, 'p.html', body)
                self.assertEqual(1, run(check_page.main, [page])[0], body)
            page = self.write(d, 'p.html', '<a href="docs/README.md">guide</a> Opus')
            self.assertEqual(1, run(check_page.main, [page])[0])
            self.assertEqual(0, run(check_page.main, [page, '--allow-term', 'docs/README.md', '--allow-term', 'Opus'])[0])
            page = self.write(d, 'p.md', '[guide](docs/README.md)')
            self.assertEqual(1, run(check_page.main, [page])[0])
            page = self.write(d, 'p.md', '[guide](https://example.org/README.md)')
            self.assertEqual(0, run(check_page.main, [page])[0])

    def test_integers_series_years_and_list_indexes(self):
        with tempfile.TemporaryDirectory() as d:
            one = self.write(d, 'one.md', '10. item\n11. item\n2024 2024\n42 and 42')
            two = self.write(d, 'two.md', '42 and 2024')
            code, out = run(check_page.main, [one, two, '--series', '--strict'])
            self.assertEqual(1, code)
            self.assertIn('42 x2', out)
            self.assertIn('numbers across files: 42 x2', out)
            self.assertNotIn('2024 x2', out)
            self.assertNotIn('10 x', out)
            self.assertEqual(0, run(check_page.main, [two, '--series', '--strict'])[0])


CONTRACTS_HLA = (
    "## Contracts at each boundary\n\n"
    "| Boundary | Operation | Preconditions | Postconditions | Errors | Idempotency key | Timeout | Retry and backoff "
    "| Ordering and delivery | Versioning | Owner | Test |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n"
    "| Intake to sender | send(message) | lead opted in | one send recorded | domain error: opted out; system error: "
    "provider down | message key | 2 s | 3 retries, exponential backoff with jitter | per lead, at-least-once "
    "| v1, additive fields only, backward compatible | sending team | consumer-driven contract test |\n"
)
TOPOLOGY = (
    "## Topology and coupling\n\n"
    "The intake service, the sender worker, the queue and the database run apart. The sender owns the send log.\n\n"
    "| Pair | Sync or async | Shared data | Temporal coupling | Replace or scale alone |\n|---|---|---|---|---|\n"
    "| Intake to sender | asynchronous, through the queue | none | none | replace the sender: only the adapter "
    "changes; scale the worker alone |\n"
)
CONTRACTS_HLD_EXTRA = (
    "\nThe request schema is in the block below. The state machine of a send is pending, sent, failed, unknown.\n"
    "An unknown result (timeout after the provider accepted) is resolved by a status query with the same key.\n"
)


class StageSectionTests(unittest.TestCase):
    def write(self, folder, name, text):
        path = Path(folder) / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def test_without_stage_no_structure_is_required(self):
        with tempfile.TemporaryDirectory() as d:
            page = self.write(d, "p.md", "# HLA\n\nSome text.\n")
            self.assertEqual(0, run(check_page.main, [page])[0])

    def test_every_stage_needs_a_contracts_section(self):
        with tempfile.TemporaryDirectory() as d:
            page = self.write(d, "p.md", "# Stage\n\n## In one minute\n\nText.\n")
            for stage in ["problem-domain", "as-is", "market-study", "solution-domain", "hla", "hld"]:
                with self.subTest(stage=stage):
                    code, out = run(check_page.main, [page, "--stage", stage])
                    self.assertEqual(1, code, out)
                    self.assertIn("hard  missing section: contracts", out)
            ok = self.write(d, "ok.md", "# Problem\n\n## Boundaries and contracts\n\nThe lead's channel promises one reply.\n")
            self.assertEqual(0, run(check_page.main, [ok, "--stage", "problem-domain"])[0])

    def test_architecture_stages_need_topology_and_coupling(self):
        with tempfile.TemporaryDirectory() as d:
            for stage in ["as-is", "hla", "hld"]:
                with self.subTest(stage=stage):
                    page = self.write(d, "p.md", "# X\n\n## Contracts\n\nText.\n")
                    code, out = run(check_page.main, [page, "--stage", stage])
                    self.assertEqual(1, code, out)
                    self.assertIn("missing section: topology", out)
                    self.assertIn("missing section: coupling", out)
            page = self.write(d, "p.md", "# X\n\n## Contracts\n\nText.\n")
            self.assertEqual(0, run(check_page.main, [page, "--stage", "market-study"])[0])
            code, out = run(check_page.main, [page, "--stage", "solution-domain"])
            self.assertNotIn("missing section", out)
            self.assertIn("contracts section lacks: preconditions", out)

    def test_hla_contract_and_coupling_fields(self):
        with tempfile.TemporaryDirectory() as d:
            good = self.write(d, "hla.md", "# HLA\n\n" + CONTRACTS_HLA + "\n" + TOPOLOGY)
            code, out = run(check_page.main, [good, "--stage", "hla"])
            self.assertEqual(0, code, out)
            no_key = CONTRACTS_HLA.replace("Idempotency key", "Key")
            page = self.write(d, "p.md", "# HLA\n\n" + no_key + "\n" + TOPOLOGY)
            code, out = run(check_page.main, [page, "--stage", "hla"])
            self.assertEqual(1, code, out)
            self.assertIn("contracts section lacks: idempotency", out)
            no_replace = TOPOLOGY.replace("Replace or scale alone", "Notes").replace("replace the sender", "the sender")
            page = self.write(d, "p.md", "# HLA\n\n" + CONTRACTS_HLA + "\n" + no_replace)
            code, out = run(check_page.main, [page, "--stage", "hla"])
            self.assertEqual(1, code, out)
            self.assertIn("topology and coupling section lacks: replacement", out)

    def test_fields_outside_the_contracts_section_do_not_count(self):
        with tempfile.TemporaryDirectory() as d:
            moved = "# HLA\n\n## Contracts\n\nSee below.\n\n## Notes\n\n" + CONTRACTS_HLA.split("\n", 2)[2] + "\n" + TOPOLOGY
            page = self.write(d, "p.md", moved)
            code, out = run(check_page.main, [page, "--stage", "hla"])
            self.assertEqual(1, code, out)
            self.assertIn("contracts section lacks", out)
            nested = "# HLA\n\n## Contracts\n\n### Intake to sender\n\n" + CONTRACTS_HLA.split("\n", 2)[2] + "\n" + TOPOLOGY
            self.assertEqual(0, run(check_page.main, [self.write(d, "n.md", nested), "--stage", "hla"])[0])

    def test_hld_needs_schema_state_machine_and_unknown_result(self):
        with tempfile.TemporaryDirectory() as d:
            page = self.write(d, "p.md", "# HLD\n\n" + CONTRACTS_HLA + "\n" + TOPOLOGY)
            code, out = run(check_page.main, [page, "--stage", "hld"])
            self.assertEqual(1, code, out)
            for field in ["schema", "state machine", "unknown result"]:
                self.assertIn(field, out)
            full = "# HLD\n\n" + CONTRACTS_HLA + CONTRACTS_HLD_EXTRA + "\n" + TOPOLOGY
            code, out = run(check_page.main, [self.write(d, "f.md", full), "--stage", "hld"])
            self.assertEqual(0, code, out)

    def test_html_headings_and_terms_file_for_another_language(self):
        with tempfile.TemporaryDirectory() as d:
            html_page = self.write(d, "p.html", "<h1>Problem</h1><h2>Boundaries and contracts</h2><p>One reply.</p>")
            self.assertEqual(0, run(check_page.main, [html_page, "--stage", "problem-domain"])[0])
            pt = self.write(d, "pt.md", "# Problema\n\n## Contratos nas fronteiras\n\nUma resposta.\n")
            self.assertEqual(1, run(check_page.main, [pt, "--stage", "problem-domain"])[0])
            terms = self.write(d, "t.json", json.dumps({"contracts_heading": ["contratos"]}))
            self.assertEqual(0, run(check_page.main, [pt, "--stage", "problem-domain", "--terms-file", terms])[0])


class TemplateTests(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[1]

    def test_every_stage_template_has_the_two_core_sections(self):
        refs = self.ROOT / "references"
        for name in ["1-problem-domain.md", "2-as-is.md", "3-market-study.md", "4-solution-domain.md", "5-hla.md", "6-hld.md"]:
            text = (refs / name).read_text(encoding="utf-8")
            with self.subTest(template=name):
                self.assertRegex(text, r"(?im)^## [^\n]*contract", "skeleton lacks a contracts section")
                self.assertIn("contracts-and-topology.md", text)
                if name in {"2-as-is.md", "5-hla.md", "6-hld.md"}:
                    self.assertRegex(text, r"(?im)^## [^\n]*topology and coupling")

    def test_core_reference_is_linked_and_names_its_sources(self):
        skill = (self.ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/contracts-and-topology.md", skill)
        core = (self.ROOT / "references" / "contracts-and-topology.md").read_text(encoding="utf-8")
        for pattern in ["ports and adapters", "outbox", "idempotent receiver", "anti-corruption layer", "bulkhead",
                        "circuit breaker", "connascence", "Balancing Coupling", "consumer-driven", "unknown result",
                        "decoupling check"]:
            self.assertIn(pattern.casefold(), core.casefold(), pattern)
        for loop_file in ["loop.md", "quality-gates.md"]:
            text = (self.ROOT / "references" / loop_file).read_text(encoding="utf-8")
            self.assertIn("contracts-and-topology.md", text, loop_file)


class CheckSpineTests(unittest.TestCase):
    def test_comments_and_empty_out_of_scope_reason(self):
        with tempfile.TemporaryDirectory() as d:
            spine = Path(d) / 'spine.txt'
            stage = Path(d) / 'stage.md'
            spine.write_text('G1 goal\n', encoding='utf-8')
            for body in ['<!-- G1 -->', 'n/a: G1:  \n', '<!-- n/a: G1: hidden -->']:
                stage.write_text(body, encoding='utf-8')
                code, out = run(check_spine.main, ['--spine', str(spine), str(stage)])
                self.assertEqual(1, code, out)
                self.assertIn('missing', out)
            stage.write_text('n/a: G1: not applicable here\n', encoding='utf-8')
            code, out = run(check_spine.main, ['--spine', str(spine), str(stage)])
            self.assertEqual(0, code, out)
            self.assertIn('out of scope: G1: not applicable here', out)
            stage.write_text('G1 is covered.\n', encoding='utf-8')
            self.assertEqual(0, run(check_spine.main, ['--spine', str(spine), str(stage)])[0])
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
