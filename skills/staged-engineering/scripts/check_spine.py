#!/usr/bin/env python3
"""Check that every spine item (goal, sub-objective, rule, requirement) defined in one stage is used
by every later stage of a staged-engineering series, and that no stage brings an orphan.

The check runs on the working Markdown, where stable IDs live, not on the reader page.

spine file: one item per line, "ID<TAB or space>short name" (lines starting with # are ignored).
A stage may declare an item out of its scope with a line "n/a: ID: reason" (the marker is set with --out-marker, default "n/a").

Usage:
  python -I check_spine.py --spine spine.txt stage-2.md stage-3.md stage-4.md [--orphan-prefix G --orphan-prefix R]

Exit 1 when an item is missing from a stage without an n/a line, or when --orphan-prefix is given
and a stage cites an ID with that prefix that the spine does not define.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def read_spine(path: Path) -> list[tuple[str, str]]:
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        ident, _, name = line.partition(" ") if "\t" not in line else line.partition("\t")
        items.append((ident.strip(), name.strip()))
    return items


def cited(ident: str, text: str) -> bool:
    return re.search(rf"(?<![\w.-]){re.escape(ident)}(?![\w-]|\.\d)", text) is not None


def declared_out(ident: str, text: str, marker: str = "n/a") -> bool:
    return out_reason(ident, text, marker) is not None


def out_reason(ident: str, text: str, marker: str) -> str | None:
    match = re.search(rf"^[ \t]*[-*]?[ \t]*{re.escape(marker)}[ \t]*:[ \t]*{re.escape(ident)}[ \t]*:[ \t]*(\S[^\n]*)", text, re.I | re.M)
    return match.group(1).strip() if match else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--spine", required=True)
    parser.add_argument("--orphan-prefix", action="append", default=[], help="repeat for each prefix")
    parser.add_argument("--out-marker", default="n/a", help='word that opens an out-of-scope line, e.g. "n/a"')
    parser.add_argument("stages", nargs="+")
    args = parser.parse_args(argv)
    spine = read_spine(Path(args.spine))
    known = {i for i, _ in spine}
    failed = False
    for stage in args.stages:
        text = re.sub(r"<!--.*?-->", "", Path(stage).read_text(encoding="utf-8"), flags=re.S)
        citations = re.sub(rf"^[ \t]*[-*]?[ \t]*{re.escape(args.out_marker)}[ \t]*:.*$", "", text, flags=re.I | re.M)
        missing = [f"{i} ({n})" if n else i for i, n in spine if not cited(i, citations) and not declared_out(i, text, args.out_marker)]
        orphans = []
        for prefix in args.orphan_prefix:
            found = set(re.findall(rf"(?<![\w.-])({re.escape(prefix)}-?\d+(?:\.\d+)*)(?![\w-])", text))
            orphans += sorted(found - known)
        status = "FAIL" if missing or orphans else "PASS"
        failed |= status == "FAIL"
        print(f"{status} {stage}: {len(spine) - len(missing)}/{len(spine)} spine items used")
        for item in missing:
            print(f"  missing  {item}")
        for ident, _ in spine:
            reason = out_reason(ident, text, args.out_marker)
            if reason and not cited(ident, citations):
                print(f"  out of scope: {ident}: {reason}")
        for item in orphans:
            print(f"  orphan   {item}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
