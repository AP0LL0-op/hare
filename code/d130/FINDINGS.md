# D130 — Jumpiness: a personal setting for how readily HARE calls a change (exploratory, Dec 8 2026)

One number k scales the noise level HARE assumes when judging surprise (change detection only): the surprise tests use variance (k·s)² instead of s². k < 1 is jumpy, k > 1 stubborn, k = 1 is GD exactly. Code: run130.py.

| ΔBIC vs GD (negative = better) | screen (386) | **held-out (1,116 dev)** |
|---|---|---|
| personal k (6th knob, ln n per person) | **−3,359** (bar −772) | **−8,224** (≈ −7.4/person; bar −2,232) |
| one shared k | +1,210 (fails) | +6,154 (fails) |

- Personal k beats GD in every dataset (13/13 screen, 10/10 held out). Outcome copiers are only 4–17% of the gain.
- Retest across Loosen sessions: Spearman ρ = .27, so k behaves like a state, not a trait.
- Confirmed on fresh sealed data in R133.

Prior work: Nassar et al. 2021 likelihood weight (lw), a per-person exponent on change-point evidence.
