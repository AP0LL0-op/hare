# M1f results — high-noise feedback loop fixes (Dec 10 2026)
Plan written before running: m1f-plan.md. Code: sim/closed_loop/agent6.py, run6.py. Check passed: all switches off reproduces V0 exactly; leak test passed.

## Development ranking (17 seen world types, new seeds; mean MAE; one global a, k each)
V0 17.145 · **X2 (hazard prior) 17.046** · X3 17.179 · X4 17.159 · X1 17.278 · X1+X2 17.224 · X1+X4 17.268 · X1+X2+X4 17.198 · all four 17.231.
Chosen before the test: X2. Note: the fixes aimed directly at the diagnosed loop (X1 exclude only committed changes; X4 uncertainty-aware noise conversion) did NOT help on development data. Differences are small overall (<1%). Global tuning now picks a = .1 (earlier a = 0 on fewer worlds).

## Held-out test (fresh seeds; MAE overall)
| world | V0 | X2 | BOCPD | RBO blind | RBO told |
|---|---|---|---|---|---|
| G1 σ20 h.03 | 10.58 | 10.18 | **9.45** | 11.26 | 9.37 |
| G2 σ60 h.1 | 35.89 | **33.79** | 40.73 | 46.12 | 33.66 |
| G3 σ 8↔30 h.06 | 14.13 | 14.57 | **13.10** | 14.29 | 12.41 |
| G4 regime 80, σ30 | 23.91 | **23.40** | 25.84 | 28.68 | — |
| G5 σ12 h.2 | 26.75 | 27.05 | 27.33 | **25.41** | 25.28 |
| **mean** | 22.25 | **21.80** | 23.29 | 25.15 | |

## Against the pre-set criteria
- X2 mean lower than V0: yes (21.80 vs 22.25).
- Not worse than V0 by >2% on any world: **no** — G3 is 3.1% worse (14.57 vs 14.13).
- **X2 is NOT adopted** under the rule set in advance. V0 stays.
- HARE (V0) vs BOCPD on the held-out mean: **22.25 vs 23.29 — HARE better by 4.5%** (third held-out set in a row where HARE beats the learning Bayesian on average). Per world: BOCPD better in G1 and G3; HARE better in G2, G4, G5.

## Reading
- X2 (a prior on the hazard estimate) helps in high-noise worlds (G2 33.8, within 0.1 of the told ceiling) and hurts slightly when noise switches. A hazard prior is also a form of built-in assumption; worth revisiting with a cleaner design.
- The diagnosed feedback loop is real but the obvious local fixes don't break it without costs elsewhere. Open problem for the next round; candidate direction: detect noise changes explicitly (noise-switch worlds are where every fix loses).
