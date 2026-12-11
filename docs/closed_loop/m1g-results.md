# M1g results — metaplastic noise learner (Dec 10 2026)
Plan written before running: m1g-plan.md. Code: sim/closed_loop/agent7.py, run7.py, run6_worlds.py. Checks passed: meta-off ≡ V0; leak test.

Development: V0 17.145 (a .1, k 1.3); M 17.076 (a .1, k 1.0, c .3).

## Held-out test (MAE overall)
| world | V0 | M (metaplastic) | BOCPD | RBO blind | RBO told |
|---|---|---|---|---|---|
| H1 σ 6↔35 every 120, h.05 | 13.09 | **12.71** | 12.16 | 14.14 | 10.95 |
| H2 σ ramp 8→40, h.05 | 14.12 | 14.26 | 13.87 | 16.58 | 13.30 |
| H3 σ 25, h.05 | 15.19 | 15.40 | 14.19 | 16.86 | 13.77 |
| H4 regime 70, σ 20 | 20.76 | 20.65 | 22.89 | 22.83 | — |
| H5 σ 50, h.15 | 37.16 | 37.31 | 44.94 | 43.50 | 35.67 |
| **mean** | **20.064** | 20.066 | 21.61 | 22.78 | |
Worst M vs V0 on any world: +1.4%.

## Against the pre-set criteria
- M not lower than V0 on the mean (20.066 vs 20.064 — a tie). **Not adopted.** (The 2% per-world condition was met.)
- HARE (V0) vs BOCPD: **20.06 vs 21.61 — HARE better by 7%** (fourth held-out set in a row where HARE beats the learning Bayesian on average; per world BOCPD better in H1, H2, H3, HARE better in H4, H5).

## Reading
- The metaplastic noise learner does what it was designed for — it helps when the noise switches suddenly (H1: 12.71 vs 13.09, after-change 14.65 vs 15.83) — but costs a little where noise is stable or changes slowly (H2, H3). Net zero.
- The remaining weakness is not the noise forgetting: in calm stretches BOCPD is far more settled (H3 stable error 5.06 vs 7.62). The false-alarm loop diagnosed in M1f (noise underestimated → false alarms → inflated hazard) still drives it.
- HARE's consistent advantage over the learning Bayesian comes from high-noise frequent-change and regime-switching worlds (H4, H5), where BOCPD degrades sharply.
