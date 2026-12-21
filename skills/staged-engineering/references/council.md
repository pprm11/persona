# The council that closes every stage

Every stage closes with a council. The council is a set of independent advisors. Each one reads the stage and its sources without seeing the others' findings. Advisors are read-only: they do not edit the series, the code or any system. The author merges the findings, fixes them, and runs a focused re-check. The council comes after the deterministic gates and does not replace them.

## Steps

1. **Run the deterministic gates first**: `scripts/check_page.py --stage <stage>`, `scripts/check_spine.py` and the stage's yes or no checks. They run at every council size, including when no quota is left.
2. **Size the council**: run `scripts/council_size.py` (see below). Write the plan it prints into the stage's review record.
3. **Brief each advisor** with the same frozen candidate, its sources and one lens. The lenses come from [quality-gates](quality-gates.md): well written, correct and optimized. Every advisor also applies CT-1 to CT-9 and TC-1 to TC-5 of [contracts-and-topology](contracts-and-topology.md). Use the finding format of the quality gates.
4. **Count the findings**. A finding counts when a majority of the advisors raise it independently. A finding from a minority counts too when it carries executable or authoritative evidence: a counterexample, a failing test, a recomputation, or official documentation with a link. A vote never overrules a measured fact. The author records every other finding with its disposition.
5. **Fix, then re-check**. A fresh advisor re-checks only the fixed areas, against the scenarios that failed plus one new variation. The re-check advisor is one the plan names.
6. **Report**: the tier, the quota source, the advisors per provider, counted findings by severity, the re-check result and the stopping reason. When the plan says "default" or "exhausted", say so. A gate that no advisor reviewed is labeled unverified.

## Sizing by free quota

The council adapts to the free budget of each harness account. Before a council, the skill reads the free quota per provider through an optional command named in config:

```json
{"council": {"quota_command": ["<your quota tool>", "--json"]}}
```

The command prints a JSON list with one entry per provider: `{"provider": "...", "remaining": 0.72, "reset": "<ISO time>"}`. `remaining` is the free fraction of the provider's current window, from 0 to 1. `scripts/council_size.py --config <file>` reads the config. It can also read the file named by the `STAGED_ENGINEERING_CONFIG` environment variable. It runs the command without a shell and prints the plan.

Each provider is sized by its own `remaining` share, because shares of different accounts have their own windows and never add up. A provider at or below the minimum share (default 0.02) gets nothing. The table gives what one provider can carry:

| Tier | Provider's own free share (default threshold) | Seats it can carry |
|---|---|---|
| Plenty | 0.6 or more | 3 advisors on the top model, plus a cold read |
| Medium | 0.3 or more | 2 advisors on the top model |
| Low | 0.1 or more | 2 advisors on a mid model |
| Very low | below 0.1 | 1 advisor on a mid model, plus the deterministic checks |
| Exhausted | no provider above the minimum | deterministic checks only; the council is recorded as unverified |

The council is the union of the providers' seats, capped at the largest council in the table (3 by default). The council's tier is the tier of the provider with the most headroom, and that provider's tier decides the cold read. Every council also gets one re-check advisor.

- **Spread across providers.** Seats are filled round-robin in order of headroom, so each provider with seats gets one before any gets a second, and each seat runs on its own provider's model tier. For example, 0.05 and 0.58 give a medium council: 2 top seats from the second provider and 1 mid seat from the first. The cold read and the re-check go to the provider with the most headroom. Different providers also give independent second opinions.
- **No command configured.** The plan uses the stated default tier, medium (2 advisors on the top model), and its note says so. A failing command or invalid output falls back the same way, and its note gives the reason. Put the note in the stage report.
- **Never below the deterministic gates.** No tier, fallback or empty quota skips them.
- **Configurable.** `default_tier`, `thresholds`, `min_share` and per-tier `advisors`, `model` and `cold_read` can be overridden in the same config object. "Top" and "mid" are model tiers: the harness or the user's private layer maps them to concrete models.

## Binding a quota command

This skill names no quota tool, account or provider. A user's private layer or local policy binds the command. For example, it can write a config file outside the repository and set `STAGED_ENGINEERING_CONFIG` to point at it. The command must only read quota: it must not print a credential, and it must exit nonzero when it cannot read.

## In the reader edition

The council is working-layer process. The reader edition shows the result only: no council, advisors, votes or tiers ([reader-edition](reader-edition.md)).
