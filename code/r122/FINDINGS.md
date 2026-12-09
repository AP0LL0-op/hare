# R122 — Sealed test of the engagement state (EN) on Simoens et al. (opened once, Dec 8 2026)

Half B: 52 people (exp 1: 25, exp 2: 27), opened once after the PC reproduced the cloud half-A fits exactly. One earlier attempt crashed in the loader before any fit (deviation logged in PREREG.md).

| | criterion | result | |
|---|---|---|---|
| H1 | Σ(EN − GD) ≤ −104 and more people better than worse | −60.4; 21 better / 13 worse / 18 tied | **FAIL** |
| H2 | EN reliably closer on hold stickiness | CI −.019..−.010 | **PASS** |
| H3 | session drift (reported only) | CI −.006..−.002 | pass |
| H4 | 12-cell profile not reliably worse | CI +.006..+.240 | **FAIL** |

**Verdict: EN NOT CONFIRMED; not adopted.**

- EN captures roughly a tenth of the observed hold streakiness on this task.
- Reported: on half B, GD loses to N21 (+715), RBO-S (+222) and Mish (+536); on half A, GD had beaten N21 (−584). On this short stationary-block task the comparison is close and sample-dependent.
- Method lesson: every code branch that runs on sealed data must be tested before opening; the PC must reproduce half A before half B.
