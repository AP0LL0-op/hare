# M3 FINAL-2 result (run once, Dec 10 2026): HARE unit bank comes out on top

Frozen version: m3-freeze.md (K=5 units, ν0 10, hazard scale .7, no outlier class). Worlds: m3-research.md (Y1–Y8, seeds 950000+, 60 sessions × 400). Code: sim/closed_loop/agent13.py, final_m3.py, output results/final_m3.json.

| Learner | Mean MAE | Calm | Y1 | Y2 | Y3 | Y4 | Y5 | Y6 | Y7 | Y8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE bank (K5)** | **15.339** | 7.471 | 9.80 | 23.89 | 13.41 | 19.96 | 7.67 | 24.07 | 13.31 | 10.60 |
| BOCPD (strong dev tuning) | 16.046 | 7.735 | 10.01 | 23.61 | 13.70 | 20.20 | 8.81 | 27.25 | 13.77 | 11.01 |
| BOCPD (M2 tuning) | 16.178 | 7.221 | 10.23 | 25.94 | 13.57 | 21.67 | 7.90 | 24.97 | 14.02 | 11.12 |
| RBO blind | 18.813 | 13.390 | 12.02 | 27.16 | 16.52 | 20.20 | 6.75 | 39.35 | 13.76 | 14.76 |
| delta .3 | 21.375 | 8.771 | 16.11 | 32.94 | 19.69 | 24.66 | 9.92 | 27.47 | 22.93 | 17.28 |
| RBO told (approx. ceiling) | 15.456 | 8.745 | 10.38 | 24.03 | 12.70 | 20.06 | 7.04 | 24.56 | 13.49 | 11.38 |

## Verdict against the pre-set criterion: ON TOP
- Lowest mean among non-oracle learners: yes. 15.339 vs 16.046 for the strong BOCPD.
- Beats the strong BOCPD in ≥5/8 worlds: yes, 7/8. Only Y2 (σ 30, h .12, frequent changes) is lost, by 0.28. It beats the M2-tuned BOCPD in 8/8.
- Paired check across 480 sessions: HARE − BOCPD = −0.708 MAE, bootstrap 95% CI [−0.832, −0.592]. HARE is better in 358/480 sessions. Biggest gains: Y6 σ 55 (−3.18, 58/60 sessions) and Y5 drift (−1.15, 60/60).

## Honest caveats
- It also edges out the told RBO (15.34 vs 15.46). That doesn't mean it beats an optimal observer: the told RBO is itself a one-node approximation, so it isn't a true ceiling. Exact Bayes with the true noise and hazard would do better.
- Calm-stretch error is better than the strong BOCPD (7.47 vs 7.74) but worse than the M2-tuned BOCPD (7.22), which trades worse means for calm.
- Not fully local: recycling the weakest unit needs a min-weight competition across 5 units. The readout normalization is divisive normalization (accepted as biologically plausible). Each unit's own update is local.
- Where the edge comes from: units share one learned noise level as their prior, while BOCPD restarts each segment from a fixed prior. It's a hierarchical-sharing advantage.
- Each round of selection used dev worlds only. FINAL-2 was defined in m3-research.md before any M3 fix ran, and was run once.

## Next
- Make recycling local, e.g. units self-reset when their own weight falls below a threshold. Check the cost.
- Spiking/rate version of the 5-unit bank. Genesis closed-loop. Human data as a validation check.
