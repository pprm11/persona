#!/usr/bin/env python3
"""Lexical checks on a reader page (built HTML or Markdown) of a staged-engineering series.

Hard findings (exit 1): work-file names, local paths, process narrative, revision history,
first-person process, attribution of goals or decisions, including decision labels and dates. Soft findings (exit 1 only with --strict): internal codes used as labels,
numbers repeated within one section (digits in dates and PR or card ids are ignored), size above --max-words, fewer diagrams than --min-diagrams.

With --stage (hard): the page lacks a contracts section; for as-is, hla and hld, a topology section and a
coupling section (one "Topology and coupling" heading is both); for solution-domain, hla and hld, a contracts
section without the fields that stage defines; for hla and hld, a topology and coupling section without sync or
async, shared data, temporal coupling, replacement and scaling. A heading matches in English; extend it for
another language with "contracts_heading", "topology_heading" or "coupling_heading", and a field with
"field_<name>" (spaces as underscores, e.g. "field_unknown_result") in terms.json.

These checks are lexical. They catch the patterns that are easy to see in text; a reviewer still
reads the page for the semantic rules in references/reader-edition.md.

Usage:
  python -I check_page.py page.html [more files] [--terms-file terms.json] [--strict]
         [--stage STAGE] [--min-diagrams N] [--max-words N] [--allow-term TERM] [--allow-code CODE ...] [--number-repeats N]

terms.json (optional) extends the built-in lists, for another language or house words:
  {"process": ["rodada", "votado"], "history": ["o que mudou"], "first_person": ["eu rodei"],
   "invented": ["the draw"], "attribution": ["re:decidiu por [A-Z][a-z]+"]}
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

WORK_FILE = re.compile(
    r"(?<![\w/.-])(?:[\w-]+/)*[\w-]*\d*[\w-]+\.(?:md|csv|jsonl|tsv|ipynb|txt|patch)\b", re.I
)
LOCAL_PATH = re.compile(
    r"(?:[A-Za-z]:\\(?:Users|home)\\|/home/[\w.-]+/|/Users/[\w.-]+/|~/[\w.-]+/|\.agent-work|scratchpad)",
    re.I,
)
PROCESS = [
    r"\bvot(?:e|es|ed|ing)\b", r"\bcouncil\b", r"\bthe judges\b", r"\b\d+ seats? proposed\b", r"\bwritten blind\b",
    r"\breview(?:er)?s?\s+(?:round|pass)\b", r"\b(?:first|second|third|last|\d+(?:st|nd|rd|th)?)\s+round\b",
    r"\bround\s+\d+\b", r"\bcandidates? that lost\b",
    r"\b(?:opus|sonnet|haiku|claude|codex|gpt-?\d[\w.-]*|gemini|llama|mistral)\b",
    r"\bsub-?agents?\b", r"\bsub-?sessions?\b", r"\bchecked and passes\b", r"\bgate record\b",
    r"\bhow this (?:page|document) was (?:made|built|produced)\b",
]
HISTORY = [
    r"\bwhat changed\b", r"\brevision\s+\d+\b", r"\brev\.?\s*\d+\b", r"\bchangelog\b",
    r"\bprevious (?:version|revision)\b", r"\bearlier versions?\b", r"\bremoved in revision\b",
    r"\bversion\s+\d+\s*/\s*\d+\b",
]
FIRST_PERSON = [
    r"\bI (?:ran|checked|read|tested|measured|found|reviewed|wrote|asked)\b",
    r"\bwe (?:voted|ran|reviewed|first thought|tried)\b", r"\bour reading\b", r"\bfirst we\b",
]
# Names retain case sensitivity even though lexical searches are case-insensitive.
PERSON = r"(?:(?-i:[A-Z][a-z]+)|the (?:owner|user|team lead))"
MONTH = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
DATE = rf"(?:\d{{1,4}}(?:[/-]\d{{1,2}}(?:[/-]\d{{2,4}})?)?|{MONTH})\b"
ATTRIBUTION = [
    r"\bteam decision\b",
    rf"\bdecision of (?:the team|{DATE})\b",
    r"\b(?:decided|agreed|accepted|approved)\s+on\b",
    rf"\b(?:decided|agreed|accepted|approved|settled)\s+in\s+{DATE}",
    rf"\bsettled\s+on\s+{DATE}",
    rf"\b(?:decided|approved|accepted|requested|asked|chosen|set)\s+by\s+{PERSON}\b",
    r"\bat the request of\b",
    rf"\b(?:per|on)\s+{PERSON}['’]s\s+request\b",
    rf"\b{PERSON}['’]s\s+(?:two\s+)?(?:goals?|decision|choice|rule)\b",
    rf"\bas\s+{PERSON}\s+asked\b",
]
CODE_LABEL = re.compile(r"(?<![\w#/.-])(?:[A-Z]{1,4}-?\d{1,3}(?:\.\d{1,2})?)(?![\w.-])")
NUMBER = re.compile(r"(?<![\w.,])(\d+(?:[.,]\d+)?\s?%|\d{1,3}(?:[.,]\d{3})+|\d{2,})(?![\w])")
YEAR = re.compile(r"(?:19|20)\d\d")
DIAGRAM = re.compile(r"<svg\b|<figure\b|```mermaid|class=\"mermaid\"|!\[[^\]]*\]\([^)]+\.(?:svg|png)\)", re.I)
PRE = re.compile(r"<(script|style)\b.*?</\1>", re.I | re.S)
CODE_BLOCK = re.compile(r"<(pre|code)\b.*?</\1>|```.*?```|`[^`\n]+`", re.I | re.S)
TAG = re.compile(r"<[^>]+>")
HREF = re.compile(r"\b(?:href|src)=\"[^\"]*\"", re.I)


CODE_HOST = r"https?://(?:www\.)?(?:github\.com|gitlab\.com|bitbucket\.org|codeberg\.org)/[^\s\"')]*/(?:blob|blame|tree|raw|commit)/[^\s\"')]*"
CODE_LINK_HTML = re.compile(rf"<a\b[^>]*\bhref\s*=\s*[\"']{CODE_HOST}[\"'][^>]*>.*?</a>", re.I | re.S)
CODE_LINK_MD = re.compile(rf"\[[^\]]*\]\({CODE_HOST}(?:\s+[^)]*)?\)", re.I)


def drop_code_host_links(raw: str) -> str:
    """A file name shown as a link to a code host is a source the reader can open: it is not a work file."""
    return CODE_LINK_MD.sub(" ", CODE_LINK_HTML.sub(" ", raw))


def visible_text(raw: str, keep_code: bool) -> str:
    text = PRE.sub(" ", raw)
    text = HREF.sub(" ", text)
    if not keep_code:
        text = CODE_BLOCK.sub(" ", text)
    text = re.sub(r"</?(?:p|div|h[1-6]|li|br|tr|td|th|section|article)\b[^>]*>", " ", text, flags=re.I)
    text = TAG.sub("", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)  # Markdown link targets are not reader text
    return html.unescape(text)


def find(patterns: list[str], text: str) -> list[str]:
    hits: list[str] = []
    for pattern in patterns:
        hits += [m.group(0) for m in re.finditer(pattern, text, re.I)]
    return hits


def load_terms(path: str | None) -> dict[str, list[str]]:
    if not path:
        return {}
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {k: [re.escape(t) if not t.startswith("re:") else t[3:] for t in v] for k, v in data.items()}


def check(raw: str, args: argparse.Namespace, terms: dict[str, list[str]]) -> tuple[list[str], list[str]]:
    hard: list[str] = []
    soft: list[str] = []
    with_code = visible_text(drop_code_host_links(raw), keep_code=True)
    prose = visible_text(raw, keep_code=False)
    allowed = {x.casefold() for x in args.allow_term}
    destinations = re.findall(r'''(?:href|src)\s*=\s*["']([^"']+)["']|\]\(([^)\s]+)(?:\s+[^)]*)?\)''', raw, re.I)
    relative = ' '.join(url for pair in destinations for url in pair if url and not re.match(r'https?://', url, re.I))
    files = sorted({x for x in WORK_FILE.findall(with_code + ' ' + relative) if x.casefold() not in allowed})
    if files:
        hard.append(f"work-file names: {', '.join(files[:12])}")
    paths = sorted(set(LOCAL_PATH.findall(raw)))
    if paths:
        hard.append(f"local paths: {', '.join(paths[:6])}")
    for kind, base, label in (
        ("process", PROCESS, "process narrative"),
        ("history", HISTORY, "revision history"),
        ("first_person", FIRST_PERSON, "first-person process"),
        ("attribution", ATTRIBUTION, "attribution"),
        ("invented", [], "invented terms"),
    ):
        hits = [h for h in find(base + terms.get(kind, []), prose) if h.casefold() not in allowed]
        if hits:
            counts = Counter(h.lower() for h in hits)
            hard.append(f"{label}: " + ", ".join(f"{k} x{v}" for k, v in counts.most_common(12)))
    codes = Counter(c for c in CODE_LABEL.findall(prose) if c not in set(args.allow_code))
    if codes:
        soft.append("internal codes as labels: " + ", ".join(f"{k} x{v}" for k, v in codes.most_common(15)))
    repeated = repeated_in_section(raw, args.number_repeats)
    if repeated:
        soft.append("numbers repeated within one section: " + ", ".join(f"{n} x{c}" for n, c in repeated[:15]))
    words = len(re.findall(r"\w+", prose))
    if args.max_words and words > args.max_words:
        soft.append(f"size: {words} words, ceiling {args.max_words}")
    diagrams = diagram_count(raw)
    if diagrams < args.min_diagrams:
        soft.append(f"diagrams: {diagrams}, at least {args.min_diagrams} expected")
    if args.stage:
        hard += stage_findings(raw, args.stage, terms)
    return hard, soft


DATE = re.compile(r"\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b|\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}\.\d{1,2}\.\d{2,4}\b")
ID_REF = re.compile(r"(?:#|\bPR\s?#?|\bGH-?)\d+\b|\b[A-Z][A-Z0-9]{1,}-\d+\b")
SECTION_SPLIT = re.compile(r"(?=<h[1-6]\b)|(?m:^(?=#{1,6}\s))", re.I)


def repeated_in_section(raw: str, limit: int) -> list[tuple[str, int]]:
    """Numbers repeated more than `limit` times inside one section (a heading starts a section)."""
    worst: Counter = Counter()
    for chunk in SECTION_SPLIT.split(raw):
        for n, c in number_counts(visible_text(chunk, keep_code=False)).items():
            worst[n] = max(worst[n], c)
    return [(n, c) for n, c in worst.most_common() if c > limit]


def number_counts(text: str) -> Counter:
    text = DATE.sub(" ", text)  # digits inside dates are not figures
    text = ID_REF.sub(" ", text)  # PR and card ids are not figures
    text = re.sub(r"(?m)^\s*\d+[.)]\s+", "", text)
    return Counter(n.replace(" ", "") for n in NUMBER.findall(text) if not YEAR.fullmatch(n))


# Contracts and topology are the two outputs every stage must have (references/contracts-and-topology.md).
STAGES = ["problem-domain", "as-is", "market-study", "solution-domain", "hla", "hld"]
HEADINGS = {
    "contracts": r"contract",
    "topology": r"topolog",
    "coupling": r"coupl",
}
NEEDS_TOPOLOGY = {"as-is", "hla", "hld"}
FIELDS = {
    "preconditions": r"pre-?conditions?",
    "postconditions": r"post-?conditions?",
    "errors": r"\berrors?\b",
    "idempotency": r"idempoten",
    "timeout": r"\btime-?outs?\b",
    "retry": r"\bretr(?:y|ies|ied)\b",
    "backoff": r"back-?off",
    "ordering": r"\border(?:ing|ed)\b",
    "delivery": r"at-(?:most|least)-once|effectively-once|exactly-once|delivery semantics?",
    "versioning": r"version|compatib",
    "owner": r"\bowner",
    "contract test": r"contract tests?|consumer-driven",
    "schema": r"schemas?\b",
    "state machine": r"state (?:machine|diagram)",
    "unknown result": r"unknown (?:result|outcome)",
    "sync or async": r"\b(?:a?sync|a?synchronous)\b",
    "shared data": r"shared (?:data|database|tables?|storage)|\bowns?\b",
    "temporal coupling": r"temporal",
    "replacement": r"replac",
    "scaling": r"\bscal(?:e|es|ed|ing)\b",
}
CONTRACT_FIELDS = {
    "solution-domain": ["preconditions", "postconditions", "errors", "idempotency", "ordering", "owner"],
    "hla": ["preconditions", "postconditions", "errors", "idempotency", "timeout", "retry", "backoff", "ordering",
            "delivery", "versioning", "owner", "contract test"],
}
CONTRACT_FIELDS["hld"] = CONTRACT_FIELDS["hla"] + ["schema", "state machine", "unknown result"]
COUPLING_FIELDS = ["sync or async", "shared data", "temporal coupling", "replacement", "scaling"]
HEADING_HTML = re.compile(r"<h([1-6])\b[^>]*>(.*?)</h\1\s*>", re.I | re.S)
HEADING_MD = re.compile(r"(?m)^(#{1,6})\s+(.+?)\s*#*\s*$")


def sections(raw: str) -> list[tuple[str, str]]:
    """(heading text, section body including its subsections) for every heading in HTML or Markdown."""
    found = [(m.start(), m.end(), int(m.group(1)), m.group(2)) for m in HEADING_HTML.finditer(raw)]
    found += [(m.start(), m.end(), len(m.group(1)), m.group(2)) for m in HEADING_MD.finditer(CODE_FENCE.sub(blank, raw))]
    found.sort()
    result = []
    for i, (start, end, level, title) in enumerate(found):
        stop = next((s for s, _, lv, _ in found[i + 1:] if lv <= level), len(raw))
        result.append((visible_text(title, keep_code=True).strip(), raw[end:stop]))
    return result


CODE_FENCE = re.compile(r"```.*?```", re.S)


def blank(match: re.Match) -> str:
    """Keep offsets while hiding fenced code from the Markdown heading search."""
    return re.sub(r"[^\n]", " ", match.group(0))


def stage_findings(raw: str, stage: str, terms: dict[str, list[str]]) -> list[str]:
    hard: list[str] = []
    parts = sections(raw)

    def matching(kind: str) -> list[str]:
        patterns = [HEADINGS[kind]] + terms.get(f"{kind}_heading", [])
        return [body for title, body in parts if any(re.search(p, title, re.I) for p in patterns)]

    def lacking(names: list[str], text: str) -> list[str]:
        return [n for n in names
                if not any(re.search(p, text, re.I) for p in [FIELDS[n]] + terms.get("field_" + n.replace(" ", "_"), []))]

    required = ["contracts"] + (["topology", "coupling"] if stage in NEEDS_TOPOLOGY else [])
    bodies = {kind: matching(kind) for kind in required}
    hard += [f"missing section: {kind}" for kind in required if not bodies[kind]]
    if bodies["contracts"] and stage in CONTRACT_FIELDS:
        text = visible_text(" ".join(bodies["contracts"]), keep_code=True)
        missing = lacking(CONTRACT_FIELDS[stage], text)
        if missing:
            hard.append("contracts section lacks: " + ", ".join(missing))
    if stage in {"hla", "hld"} and bodies["topology"] and bodies["coupling"]:
        text = visible_text(" ".join(bodies["topology"] + bodies["coupling"]), keep_code=True)
        missing = lacking(COUPLING_FIELDS, text)
        if missing:
            hard.append("topology and coupling section lacks: " + ", ".join(missing))
    return hard


def diagram_count(raw: str) -> int:
    # Count diagram-bearing figures as units, then count standalone diagrams.
    count = 0
    def figure(match):
        nonlocal count
        if DIAGRAM.search(match.group(0).replace(match.group(1), "", 1)) or re.search(r"<img\b", match.group(0), re.I):
            count += 1
        return " "
    remaining = re.sub(r"(<figure\b[^>]*>).*?</figure\s*>", figure, raw, flags=re.I | re.S)
    return count + len(DIAGRAM.findall(remaining))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+")
    parser.add_argument("--terms-file")
    parser.add_argument("--allow-term", action="append", default=[], help="allow an exact matched term or work-file name; repeatable")
    parser.add_argument("--series", action="store_true", help="report numbers appearing in multiple files")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--stage", choices=STAGES,
                        help="require the stage's contracts section and, for as-is, hla and hld, its topology and "
                             "coupling section, with the fields that stage must define")
    parser.add_argument("--min-diagrams", type=int, default=0)
    parser.add_argument("--max-words", type=int, default=0)
    parser.add_argument("--number-repeats", type=int, default=1,
                        help="a number may appear this many times before it is reported (default 1)")
    parser.add_argument("--allow-code", nargs="*", default=[],
                        help="codes that are real names for the reader, e.g. a norm or a card id")
    args = parser.parse_args(argv)
    terms = load_terms(args.terms_file)
    failed = False
    series_numbers = Counter()
    for name in args.files:
        raw = Path(name).read_text(encoding="utf-8", errors="replace")
        series_numbers.update(number_counts(visible_text(raw, keep_code=False)).keys())
        hard, soft = check(raw, args, terms)
        status = "FAIL" if hard or (args.strict and soft) else "PASS"
        failed |= status == "FAIL"
        print(f"{status} {name}")
        for item in hard:
            print(f"  hard  {item}")
        for item in soft:
            print(f"  soft  {item}")
    repeated_series = [(n, count) for n, count in series_numbers.items() if count > 1]
    if args.series and repeated_series:
        print("  soft  numbers across files: " + ", ".join(f"{n} x{count}" for n, count in repeated_series))
        failed |= args.strict
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
