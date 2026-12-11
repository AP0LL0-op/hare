# M2 FINAL result (run once, Dec 10 2026)

Frozen version: m2-dev-choice.md (two HARE modules + local error-weighted mix). Worlds: m2-plan.md (Z1–Z8, seeds 900000+, 60 sessions × 400 trials). Code: sim/closed_loop/final_m2.py, output results/final_m2.json.

| Learner | Mean MAE | Calm | Z1 | Z2 | Z3 | Z4 | Z5 | Z6 | Z7 | Z8 |
|---|---|---|---|---|---|---|---|---|---|---|
| HARE (agent, 2-module) | **16.024** | 7.803 | 9.96 | 24.84 | 13.72 | 23.88 | 8.16 | 17.69 | 17.64 | 12.30 |
| BOCPD (dev-tuned) | 16.039 | **7.363** | 10.03 | 25.73 | 13.31 | 23.83 | 8.67 | 17.22 | 17.66 | 11.85 |
| RBO blind | 18.859 | 13.874 | 10.13 | 29.55 | 15.05 | 26.57 | 7.84 | 30.49 | 17.67 | 13.58 |
| delta .3 | 22.081 | 9.202 | 17.52 | 31.55 | 21.01 | 27.37 | 13.30 | 21.31 | 25.68 | 18.93 |
| RBO told (ceiling) | 15.700 | 9.544 | 9.80 | 24.24 | 12.66 | 24.00 | 7.89 | 17.64 | 17.55 | 11.81 |

(Told RBO in Z4 used h .06, the average of the two regimes, so it isn't an exact ceiling there.)

## Verdict against the pre-set criterion: NOT on top
- Lowest non-oracle mean: yes, but only by 0.015. That's a tie in practice.
- Beats BOCPD in ≥5/8 worlds: no, 4/8 (Z1, Z2, Z5, Z7).
- Losses: Z3 (noise switch), Z4 (outlier regime, a near tie), Z6 (σ 45), Z8 (noise ramp). These are the same calm-stretch and changing-noise weaknesses seen on dev. BOCPD's calm error is better (7.36 vs 7.80).
- Dev overstated the win: 21/27 dev worlds became 4/8 here. That's the cost of selecting on dev after many rounds.

## What it does show
- A fully local, self-tuning learner matches a full Bayesian change-point model that learns its noise, and gets within 0.32 MAE of the observer that is told the true noise and hazard.
- It beats the blind reduced-Bayesian observer and the delta rule in every world, except RBO blind in Z5 (drift).

## If continuing
- This FINAL set is now used. A new held-out set (FINAL-2, new seeds and new world kinds) must be defined before any more dev rounds.
- The target is clear: calm-stretch error under changing or high noise. BOCPD wins there because its run-length posterior averages over many past points. The best local candidate is a few-node run-length mixture driven by HARE's learned noise, rather than a second module.
