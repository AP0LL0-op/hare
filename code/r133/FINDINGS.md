# R133 — HARE-6 (GD + jumpiness k) sealed test: CONFIRMED (Dec 9 2026)

Pre-registered (PREREG133.md). Data: Foucault & Meyniel 2024, magnitude task, 3-way split on arrival (code/fm24). Split B (38 people) opened once after check133 (PC reproduced the cloud split-A fits exactly) and FROZEN133.txt. Split C (37 people) remains sealed for the next major version.

## Pre-registered criteria
| | split B | bar | result |
|---|---|---|---|
| P1 Σ(HARE-6 − GD) | **−1,517** (−39.9/person) | ≤ −76 | PASS |
| P1 one-sided Wilcoxon | **p = .0038** | < .05 | PASS |
| P2 profile error, HARE-6 vs GD | 2.28 vs 2.58, CI −1.38..+.42 | CI lower bound ≤ 0 | PASS |

**Verdict: HARE-6 CONFIRMED. HARE v2 = 6 knobs: a, θ, f, lapse, c, k.**

## Full report
- 21/38 people better; only 1 copier on split B (−534), the other 37 give −983.
- Best k: 17 at k = 1 (GD), 13 jumpier, 8 more stubborn.
- Full-jump share: observed .116; GD .083, HARE-6 .090. Zero share matched by both (.29).
- **Noise-blind N21 beats HARE-6 narrowly on the total (+113)**, though HARE-6 is better for 23/38 people. On split A, HARE-6 had won by −294.
- HARE-6 − RBO-S-blind −2,689 (35/38); HARE-6 − Mish −1,563 (30/38). HARE-6 + settling counter − HARE-6 −417 (reported only).
- Limitations: between-session feedback is not modeled; k is state-like across sessions (retest ρ = .27).

Credits: Foucault & Meyniel 2024 (data); Nassar, Waltz, Albrecht, Gold & Frank 2021 (likelihood weight, the published analogue of k).
