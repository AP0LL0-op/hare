# M5m FINAL-13 result (run once, Dec 12 2026): D1 (continuous millisecond pool memory) ON TOP 6/8 and robust to mistuning, but costs +0.17 vs C2

Defined: m5m-final13-definition.md (before dev). Frozen: m5m-d1-freeze.md. Code: nmpool.c, agent25.py, final_m5m.py; output results/final_m5m.json, results/final_m5m.log (resumable run; per-learner checkpoint results/final_m5m_partial.json).

| Learner | Mean | Calm | W1 | W2 | W3 | W4 | W5 | W6 | W7 | W8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE D1 (continuous pool memory)** | **15.847** | 4.856 | 7.81 | 24.01 | 14.64 | 17.51 | 10.81 | 23.73 | 12.12 | 16.15 |
| HARE C2 | 15.679 | 4.832 | 7.76 | 23.69 | 14.28 | 17.33 | 10.77 | 23.63 | 11.94 | 16.04 |
| HARE C1 | 15.616 | 4.809 | 7.75 | 23.58 | 14.25 | 17.18 | 10.74 | 23.53 | 11.94 | 15.96 |
| HARE spiking B1.3 | 15.569 | 4.832 | 7.70 | 23.44 | 14.19 | 17.13 | 10.64 | 23.70 | 11.97 | 15.78 |
| HARE rate bank | 15.537 | 4.879 | 7.65 | 23.58 | 14.26 | 16.99 | 10.67 | 23.47 | 11.97 | 15.71 |
| BOCPD (strong dev tuning) | 16.254 | 5.162 | 9.05 | 24.04 | 14.53 | 17.66 | 11.72 | 24.40 | 12.54 | 16.09 |
| RBO blind | 16.739 | 7.930 | 8.08 | 30.08 | 15.98 | 17.31 | 10.38 | 22.99 | 12.38 | 16.70 |
| delta .3 | 24.816 | 6.347 | 16.51 | 30.40 | 23.12 | 25.52 | 18.12 | 38.10 | 20.59 | 26.16 |
| RBO told (approx. ceiling) | 15.592 | 6.152 | 7.89 | 23.97 | 14.04 | 17.19 | 10.37 | 23.08 | 12.12 | 16.06 |

## Verdict: ON TOP (by the rule)
- Lowest mean among non-oracle competitors (15.847 vs BOCPD 16.254); beats BOCPD in 6/8 (loses W3 noise switching by 0.11, W8 rising hazard by 0.06).
- Per session vs BOCPD: −0.407, 95% CI [−0.475, −0.337], better in 353/480. This margin is smaller than the C-series' (≈ −0.7).

## Cost
- **D1 − C2: +0.168, 95% CI [+0.123, +0.213]** (dev predicted ≈ +0.28). Replacing the trial-level integrator with real continuous LIF pools costs accuracy.
- D1 − C1: +0.231; D1 − B1.3: +0.278. Total cost of the full spiking build vs the rate bank on this set: +0.31.

## Robustness (pre-declared: ±0.5% recurrent mistuning, worlds W2 + W6)
| | −0.5% | +0.5% |
|---|---|---|
| **D1 (bistable pools)** | **+0.08** | **+0.07** |
| C2 (trial-level integrator) | +0.26 | **+4.09** (runaway) |

The robust-integrator design does what it was built for: mistuning that wrecks C2 barely moves D1.

## Side check: people (exploratory)
78 Nassar 2021 people, change-point sequences: D1 22.40 (people 28.86); beats all 78.

## What it means
- The neuromodulator organ's memory is now real millisecond spiking dynamics running continuously, and it is robust to the tuning errors that broke C2. That trade buys robustness at an accuracy cost (+0.17), most likely from the coarse 50-pool memory (2% value steps, about 0.17 pulses per trial for the hazard) and the calibrated log-average for noise.
- Obvious lever (not tested; lost to a sandbox restart): 100+ pools. Tightening this is worth one more round if the cost matters for Arche.
- Remaining trial-level structure: HARE's own inference (one 200 ms LIF window per outcome) → D2.
FINAL-13 is now used.
