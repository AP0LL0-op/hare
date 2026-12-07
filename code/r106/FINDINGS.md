# R106 — Mish with post-reset decay (Dec 7 2026)

Pre-registered (claude/round106-prereg.md). 1,400 development people (963 original + 437 Seow). Run on Vincent's PC.

## Result — partial (not adopted)
| variant | Σ ΔBIC vs Mish: development (963) | Seow (437) |
|---|---|---|
| count since change, no parameter | −87 | −171 |
| **count, gain .5 (best overall)** | **+14** | **−494** |
| count, gain 1 / 2 | +1,431 / +7,208 | −232 / +1,531 |
| fading trace λ .5 / .7 / .85 | +6,175 / +10,289 / +19,153 | −468 / +551 / +3,175 |
| fair Bayesian (RBO-S), for reference | +14,754 | −547 |
- Best variant (gain .5): development tie with Mish (+14); Seow −494 (bar −874) and 53 short of the fair Bayesian model → pre-registered **partial**.
- Behavior: development equal (4.01 vs 4.00, CI −.09..+.07); **Seow clearly better** (3.92 vs 4.22, CI −.38..−.21).

## What it means
- A small post-reset boost helps on the Vaghi task and brings Mish level with the fair Bayesian model there, with better group behavior; on the
  change-point development tasks it adds nothing (strong boosts hurt badly). The Bayesian edge on Seow looks like post-change uncertainty, and it's task-specific.
- Overall standing vs the fair Bayesian model: development −14.8k (Mish far better), Foucault sealed −4.9k (better), Seow tie.
- Possible next: boost strength as a per-person trait (55% of Seow people prefer the boosted version), or task-dependent boost; then a fresh sealed test.

Files: PREREG.md, swap106.py, run106.py, results106.json (PC), analyze106.py, summary106.json, chart106.py/png.
