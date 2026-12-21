#!/usr/bin/env python3
"""Last check before a built page is published: was it built by build_page.py, and did its gates pass?

A page made by a local generator that skipped build_page.py, or whose build failed and was published
anyway, has no reader or no passing gate stamp. Exit 1 lists why; exit 0 means the page may go out.

Usage: python -I publish_check.py built.html [more.html]
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

READER_MARK = "Reader: reading aids"
STAMP = re.compile(r'<meta name="reader-build" content="([^"]*)">')
CODE = re.compile(r"<(pre|code)\b([^>]*)>(.*?)</\1>", re.S | re.I)
MERMAID_SOURCE = re.compile(
    r"^\s*(?:%%\{init|accTitle|accDescr|(?:flowchart|graph)\s+(?:LR|RL|TB|TD|BT)\b|sequenceDiagram|stateDiagram|classDiagram|erDiagram)",
    re.M,
)


def problems(text: str) -> list[str]:
    found = []
    if READER_MARK not in text:
        found.append("no reader: the page was not built with build_page.py (popovers, links, back and zoom are missing)")
    stamp = STAMP.search(text)
    if not stamp:
        found.append("no gate stamp: build the page with build_page.py; a local generator alone is not enough")
    elif not stamp.group(1).startswith("gates=pass"):
        found.append(f"gates did not pass ({stamp.group(1)}): fix the build findings, do not publish around them")
    for tag, attrs, body in CODE.findall(text):
        if "mermaid" in attrs:
            continue
        if MERMAID_SOURCE.search(html.unescape(re.sub(r"<[^>]+>", "", body))):
            found.append(f"mermaid source in a <{tag}> block: the figure would show as text")
            break
    return found


def main(argv=None) -> int:
    paths = (argv if argv is not None else sys.argv[1:])
    if not paths:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    bad = 0
    for p in paths:
        found = problems(Path(p).read_text(encoding="utf-8"))
        print(f"{'FAIL' if found else 'PASS'} {p}")
        for f in found:
            print(f"  {f}")
        bad += bool(found)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
