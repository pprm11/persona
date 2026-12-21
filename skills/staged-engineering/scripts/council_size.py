#!/usr/bin/env python3
"""Size the council that closes a stage from the free quota of each provider account.

The council never replaces the deterministic gates: they run at every size, including when no quota is left.

Config (JSON, from --config or the STAGED_ENGINEERING_CONFIG environment variable; both optional):
  {"council": {
     "quota_command": ["my-quota-tool", "--json"],   # optional; a list (no shell) or a string split with shlex
     "default_tier": "medium",                       # used when no command is configured or it fails
     "thresholds": {"plenty": 0.6, "medium": 0.3, "low": 0.1},
     "min_share": 0.02,                              # a provider below this share gets no advisor
     "tiers": {"plenty": {"advisors": 3, "model": "top", "cold_read": true}}
  }}

The quota command prints a JSON list, one object per provider:
  [{"provider": "a", "remaining": 0.72, "reset": "2026-12-21T00:00:00Z"}]
"remaining" is the free fraction of the provider's window (0 to 1); "reset" is optional.

Usage: python -I council_size.py [--config council.json]   prints the plan as JSON
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any

DETERMINISTIC_GATES = ["check_page.py --stage <stage>", "check_spine.py", "the stage's yes or no checks"]
DEFAULT_TIER = "medium"
THRESHOLDS = {"plenty": 0.6, "medium": 0.3, "low": 0.1}
MIN_SHARE = 0.02
TIERS: dict[str, dict[str, Any]] = {
    "plenty": {"advisors": 3, "model": "top", "cold_read": True},
    "medium": {"advisors": 2, "model": "top", "cold_read": False},
    "low": {"advisors": 2, "model": "mid", "cold_read": False},
    "very low": {"advisors": 1, "model": "mid", "cold_read": False},
}
COMMAND_TIMEOUT_S = 30


class QuotaError(Exception):
    pass


def tier_for(free: float, thresholds: dict[str, float]) -> str:
    for name in ("plenty", "medium", "low"):
        if free >= thresholds[name]:
            return name
    return "very low"


def seats_by_provider(usable: list[dict[str, Any]], tiers: dict[str, dict[str, Any]],
                      thresholds: dict[str, float]) -> list[dict[str, Any]]:
    """Each account carries the seats and model of its own tier; shares of different accounts never add up.

    The union is capped at the largest council in the tier table and filled round-robin by headroom, so
    that each account with seats gets one before any account gets a second.
    """
    ordered = sorted(usable, key=lambda q: -q["remaining"])
    own = {q["provider"]: tiers[tier_for(q["remaining"], thresholds)] for q in ordered}
    cap = max(spec["advisors"] for spec in tiers.values())
    left = {name: spec["advisors"] for name, spec in own.items()}
    count = {name: 0 for name in own}
    taken = 0
    while taken < cap and any(left.values()):
        for name in own:
            if taken < cap and left[name]:
                count[name] += 1
                left[name] -= 1
                taken += 1
    return [{"provider": name, "count": n, "model": own[name]["model"]} for name, n in count.items() if n]


def size_council(quotas: list[dict[str, Any]] | None, config: dict[str, Any]) -> dict[str, Any]:
    thresholds = {**THRESHOLDS, **config.get("thresholds", {})}
    tiers = {name: {**spec, **config.get("tiers", {}).get(name, {})} for name, spec in TIERS.items()}
    plan: dict[str, Any] = {"deterministic_gates": list(DETERMINISTIC_GATES), "quotas": quotas}
    if quotas is None:
        tier = config.get("default_tier", DEFAULT_TIER)
        spec = tiers[tier]
        advisors = [{"provider": "unspecified", "count": spec["advisors"], "model": spec["model"]}]
        return {**plan, "tier": tier, "advisors": advisors,
                "cold_read": {"provider": "unspecified", "model": spec["model"]} if spec["cold_read"] else None,
                "recheck": {"provider": "unspecified", "model": spec["model"]}}
    usable = [q for q in quotas if q["remaining"] > config.get("min_share", MIN_SHARE)]
    if not usable:
        return {**plan, "tier": "exhausted", "advisors": [], "cold_read": None, "recheck": None,
                "note": "no provider has free quota: run the deterministic gates only and record the council as unverified"}
    best = max(usable, key=lambda q: q["remaining"])
    tier = tier_for(best["remaining"], thresholds)
    spec = tiers[tier]
    seat = {"provider": best["provider"], "model": spec["model"]}
    return {**plan, "tier": tier, "advisors": seats_by_provider(usable, tiers, thresholds),
            "cold_read": dict(seat) if spec["cold_read"] else None, "recheck": dict(seat)}


def read_quotas(command: str | list[str]) -> list[dict[str, Any]]:
    argv = shlex.split(command) if isinstance(command, str) else list(command)
    try:
        done = subprocess.run(argv, capture_output=True, text=True, timeout=COMMAND_TIMEOUT_S, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise QuotaError(f"{type(exc).__name__}: {exc}") from exc
    if done.returncode != 0:
        raise QuotaError(f"exit {done.returncode}")
    try:
        data = json.loads(done.stdout)
    except json.JSONDecodeError as exc:
        raise QuotaError("output is not JSON") from exc
    if not isinstance(data, list) or not data:
        raise QuotaError("output is not a nonempty list")
    quotas = []
    for item in data:
        remaining = item.get("remaining") if isinstance(item, dict) else None
        if not isinstance(item, dict) or not isinstance(item.get("provider"), str) \
                or not isinstance(remaining, (int, float)) or not 0 <= remaining <= 1:
            raise QuotaError(f"bad entry: {item!r}")
        quotas.append({"provider": item["provider"], "remaining": float(remaining), "reset": item.get("reset")})
    return quotas


def plan_from_config(config: dict[str, Any]) -> dict[str, Any]:
    council = config.get("council", {})
    command = council.get("quota_command")
    default = council.get("default_tier", DEFAULT_TIER)
    if not command:
        plan = size_council(None, council)
        return {**plan, "quota_source": "default",
                "note": f"no quota command configured: used the default tier '{default}'; say so in the stage report"}
    try:
        quotas = read_quotas(command)
    except QuotaError as exc:
        plan = size_council(None, council)
        return {**plan, "quota_source": "default",
                "note": f"quota command failed ({exc}): used the default tier '{default}'; say so in the stage report"}
    plan = size_council(quotas, council)
    return {**plan, "quota_source": "command", "note": plan.get("note", "sized from the quota command")}


def load_config(path: str | None) -> tuple[dict[str, Any], str | None]:
    path = path or os.environ.get("STAGED_ENGINEERING_CONFIG")
    if not path:
        return {}, None
    file = Path(path)
    if not file.is_file():
        return {}, f"config not found: {file.name}"
    return json.loads(file.read_text(encoding="utf-8")), None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", help="JSON config with a 'council' object (default: $STAGED_ENGINEERING_CONFIG)")
    args = parser.parse_args(argv)
    config, problem = load_config(args.config)
    plan = plan_from_config(config)
    if problem:
        plan["note"] = f"{problem}; {plan['note']}"
    print(json.dumps(plan, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
