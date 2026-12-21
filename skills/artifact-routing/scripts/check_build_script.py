#!/usr/bin/env python3
"""Lint a local build script that calls this skill's gates: a failing gate must fail the build.

A series once shipped broken figures because its build ran `set -e` and piped build_page.py into
`tail -3`: the pipe took tail's exit code, so the gate's exit 1 never stopped anything. This lint
flags the patterns that hide a gate's exit code, and a script that builds pages without running
publish_check.py on them.

Shell and Makefile: a gate piped into another command without `set -o pipefail`; `|| true`, `|| :`
or `; true` after a gate. Python: subprocess.run or call on a gate without check=True.
Scripts that call no gate are ignored.

Usage: python -I check_build_script.py build.sh [make.py ...]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

GATES = ("build_page", "mermaid_gate", "svg_gate", "privacy_scan", "publish_check",
         "check_page", "check_spine", "controlled_check", "fidelity")
GATE = re.compile(r"\b(?:%s)(?:\.py)?\b" % "|".join(GATES))
PIPEFAIL = re.compile(r"set\s+-[a-z]*o\s*pipefail|set\s+-o\s+pipefail|SHELLFLAGS.*pipefail")
PIPE_AFTER = re.compile(r"(?<!\|)\|(?!\|)\s*(?:tail|head|grep|tee|less|sed|awk|cut|sort)\b")
SWALLOW = re.compile(r"\|\|\s*(?:true|:)\b|;\s*true\b|\|\|\s*exit\s+0\b")
PY_CALL = re.compile(r"subprocess\.(?:run|call|Popen)\((.*)")


def _shell(text: str) -> list[str]:
    found = []
    pipefail = bool(PIPEFAIL.search(text))
    for n, line in enumerate(text.splitlines(), 1):
        code = line.split("#", 1)[0]
        for segment in re.split(r";|&&", code):
            if not GATE.search(segment):
                continue
            if PIPE_AFTER.search(segment[GATE.search(segment).start():]) and not pipefail:
                found.append(f"line {n}: a gate is piped into another command without `set -o pipefail`; its exit code is lost")
        tail = code[GATE.search(code).start():] if GATE.search(code) else ""
        swallow = SWALLOW.search(tail)
        if swallow:
            found.append(f"line {n}: `{swallow.group(0).strip()}` after a gate hides its failure")
    return found


def _python(text: str) -> list[str]:
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        m = PY_CALL.search(line)
        if m and GATE.search(m.group(1)) and "check=True" not in m.group(1):
            found.append(f"line {n}: a gate runs through subprocess without check=True; its failure is ignored")
    return found


def problems(text: str, name: str) -> list[str]:
    if not GATE.search(text):
        return []
    found = _python(text) if name.endswith(".py") else _shell(text)
    if re.search(r"\bbuild_page\b", text) and not re.search(r"\bpublish_check\b", text):
        found.append("the script builds pages but never runs publish_check.py on the built files")
    return found


def main(argv=None) -> int:
    paths = argv if argv is not None else sys.argv[1:]
    if not paths:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    bad = 0
    for p in paths:
        found = problems(Path(p).read_text(encoding="utf-8"), Path(p).name)
        print(f"{'FAIL' if found else 'PASS'} {p}")
        for f in found:
            print(f"  {f}")
        bad += bool(found)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
