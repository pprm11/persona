#!/usr/bin/env python3
"""Lexical checks on a reader page (built HTML or Markdown) of a staged-engineering series.

Hard findings (exit 1): work-file names, local paths, process narrative, revision history,
first-person process. Soft findings (exit 1 only with --strict): internal codes used as labels,
numbers repeated across the page, size above --max-words, fewer diagrams than --min-diagrams.

These checks are lexical. They catch the patterns that are easy to see in text; a reviewer still
reads the page for the semantic rules in references/reader-edition.md.

Usage:
  python -I check_page.py page.html [more files] [--terms-file terms.json] [--strict]
         [--min-diagrams N] [--max-words N] [--allow-code CODE ...] [--number-repeats N]

terms.json (optional) extends the built-in lists, for another language or house words:
  {"process": ["rodada", "votado"], "history": ["o que mudou"], "first_person": ["eu rodei"],
   "invented": ["the draw"]}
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
    r"\bvot(?:e|es|ed|ing)\b", r"\bcouncil\b", r"\bjudges?\b", r"\bseats?\b", r"\bsorters?\b",
    r"\breview(?:er)?s?\s+(?:round|pass)\b", r"\b(?:first|second|third|last|\d+(?:st|nd|rd|th)?)\s+round\b",
    r"\bround\s+\d+\b", r"\bblind(?:ly)?\b", r"\bfinalists?\b", r"\bcandidates? that lost\b",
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
CODE_LABEL = re.compile(r"(?<![\w#/.-])(?:[A-Z]{1,4}-?\d{1,3}(?:\.\d{1,2})?)(?![\w.-])")
NUMBER = re.compile(r"(?<![\w.,])(\d{1,3}(?:[.,]\d{3})+|\d{3,}|\d+(?:[.,]\d+)?\s?%)(?![\w])")
YEAR = re.compile(r"(?:19|20)\d\d")
DIAGRAM = re.compile(r"<svg\b|<figure\b|```mermaid|class=\"mermaid\"|!\[[^\]]*\]\([^)]+\.(?:svg|png)\)", re.I)
PRE = re.compile(r"<(script|style)\b.*?</\1>", re.I | re.S)
CODE_BLOCK = re.compile(r"<(pre|code)\b.*?</\1>|```.*?```|`[^`\n]+`", re.I | re.S)
TAG = re.compile(r"<[^>]+>")
HREF = re.compile(r"\b(?:href|src)=\"[^\"]*\"", re.I)


def visible_text(raw: str, keep_code: bool) -> str:
    text = PRE.sub(" ", raw)
    text = HREF.sub(" ", text)
    if not keep_code:
        text = CODE_BLOCK.sub(" ", text)
    text = TAG.sub(" ", text)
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
    with_code = visible_text(raw, keep_code=True)
    prose = visible_text(raw, keep_code=False)
    files = sorted(set(WORK_FILE.findall(with_code)))
    if files:
        hard.append(f"work-file names: {', '.join(files[:12])}")
    paths = sorted(set(LOCAL_PATH.findall(raw)))
    if paths:
        hard.append(f"local paths: {', '.join(paths[:6])}")
    for kind, base, label in (
        ("process", PROCESS, "process narrative"),
        ("history", HISTORY, "revision history"),
        ("first_person", FIRST_PERSON, "first-person process"),
        ("invented", [], "invented terms"),
    ):
        hits = find(base + terms.get(kind, []), prose)
        if hits:
            counts = Counter(h.lower() for h in hits)
            hard.append(f"{label}: " + ", ".join(f"{k} x{v}" for k, v in counts.most_common(12)))
    codes = Counter(c for c in CODE_LABEL.findall(prose) if c not in set(args.allow_code))
    if codes:
        soft.append("internal codes as labels: " + ", ".join(f"{k} x{v}" for k, v in codes.most_common(15)))
    numbers = Counter(n.replace(" ", "") for n in NUMBER.findall(prose) if not YEAR.fullmatch(n))
    repeated = [(n, c) for n, c in numbers.most_common() if c > args.number_repeats]
    if repeated:
        soft.append("numbers repeated: " + ", ".join(f"{n} x{c}" for n, c in repeated[:15]))
    words = len(re.findall(r"\w+", prose))
    if args.max_words and words > args.max_words:
        soft.append(f"size: {words} words, ceiling {args.max_words}")
    diagrams = len(DIAGRAM.findall(raw))
    if diagrams < args.min_diagrams:
        soft.append(f"diagrams: {diagrams}, at least {args.min_diagrams} expected")
    return hard, soft


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+")
    parser.add_argument("--terms-file")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--min-diagrams", type=int, default=0)
    parser.add_argument("--max-words", type=int, default=0)
    parser.add_argument("--number-repeats", type=int, default=1,
                        help="a number may appear this many times before it is reported (default 1)")
    parser.add_argument("--allow-code", nargs="*", default=[],
                        help="codes that are real names for the reader, e.g. a norm or a card id")
    args = parser.parse_args(argv)
    terms = load_terms(args.terms_file)
    failed = False
    for name in args.files:
        hard, soft = check(Path(name).read_text(encoding="utf-8", errors="replace"), args, terms)
        status = "FAIL" if hard or (args.strict and soft) else "PASS"
        failed |= status == "FAIL"
        print(f"{status} {name}")
        for item in hard:
            print(f"  hard  {item}")
        for item in soft:
            print(f"  soft  {item}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
