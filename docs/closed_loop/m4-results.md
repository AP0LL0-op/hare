# M4 FINAL-3 result (run once, Dec 10 2026): the locally recruited bank is on top, and locality cost nothing

Frozen version: m4-freeze.md (K5 bank; recruitment by own-weight excitability + noisy WTA through shared inhibition, T .3). Worlds: m4-plan.md (X1–X8, seeds 980000+, 60 × 400). Code: sim/closed_loop/agent14.py, final_m4.py, results/final_m4.json.

| Learner | Mean | Calm | X1 | X2 | X3 | X4 | X5 | X6 | X7 | X8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE bank, local recruitment** | **15.557** | 7.320 | 11.95 | 25.37 | 15.39 | 18.98 | 9.81 | 13.01 | 14.80 | 15.15 |
| HARE bank, argmin (M3) | 15.557 | 7.316 | 11.95 | 25.35 | 15.40 | 18.98 | 9.81 | 13.00 | 14.81 | 15.16 |
| BOCPD (strong dev tuning) | 16.101 | 7.656 | 12.48 | 27.31 | 15.62 | 19.18 | 10.46 | 13.59 | 14.76 | 15.42 |
| RBO blind | 19.643 | 14.346 | 13.01 | 35.30 | 19.60 | 20.47 | 9.77 | 23.25 | 16.86 | 18.89 |
| delta .3 | 22.084 | 9.337 | 21.21 | 31.23 | 21.11 | 24.05 | 15.61 | 18.59 | 22.49 | 22.39 |
| RBO told (approx. ceiling) | 15.811 | 8.886 | 12.35 | 25.93 | 14.41 | 19.29 | 9.55 | 14.31 | 15.10 | 15.54 |

## Verdict: ON TOP (pre-set criterion met)
- Lowest non-oracle mean: 15.557 vs 16.101 for BOCPD.
- Beats BOCPD in 7/8 worlds. It loses X7 (t-noise, df 4) by 0.04.
- Per session: local − BOCPD = −0.544, 95% CI [−0.621, −0.470]. Local is better in 364/480 sessions.
- Cost of locality versus argmin recycling: 0.000 mean difference per session.
- Calm-stretch error is also better than BOCPD (7.32 vs 7.66).

## Replication across held-out sets
The bank design has now beaten BOCPD on two separate held-out sets with different world kinds: FINAL-2 (argmin bank, 7/8, −0.71) and FINAL-3 (local bank, 7/8, −0.54).

## Caveats
- Units still do exact arithmetic (means, counts, Student-t likelihood), not spikes.
- Recruitment uses a noisy winner-take-all through shared inhibition. That's an interaction among units, but the standard biological one.
- The told RBO is only an approximate ceiling. Exact Bayes with the true noise and hazard would do better than everything here.
- Biology mapping (hippocampal map flickering, LC-NE reset, excitability-based allocation) is plausible correspondence, not evidence that brains work this way.
