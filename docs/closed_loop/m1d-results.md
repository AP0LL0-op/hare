# M1d results — self-tuning commit share, new worlds (Dec 10 2026)
Plan written before running: m1d-plan.md. Code: sim/closed_loop/agent4.py, run4.py. All learners passed the leak test.

## Frozen global knobs (tuned on the 7 training worlds)
HARE V0/V1/V2: a = 0, k = 1 (all three). BOCPD: hazard .02, prior noise SD 5. Delta: α .7. RBO blind: σ = R/20 = 15, h .1 (fixed by design, not tuned).

## Test MAE (overall) on new worlds
| world | HARE V0 | HARE V1 | HARE V2 | BOCPD | RBO blind | delta |
|---|---|---|---|---|---|---|
| N1 drift only (σ 10) | 5.52 | 5.48 | 5.48 | 5.80 | **4.81** | 6.28 |
| N2 hazard switch (σ 15) | 17.77 | 17.99 | 17.99 | 18.05 | **17.06** | 21.18 |
| N3 heavy-tailed noise | 11.38 | 11.49 | 11.49 | **10.60** | **10.60** | 13.89 |
| N4 regime variant (60-trial blocks, 25% outliers) | 20.83 | **20.54** | **20.54** | 22.62 | 22.39 | 23.79 |
| N5 clean σ 15 h .08 | 14.39 | 14.64 | 14.65 | 13.91 | 13.62 | 17.67 |
| **mean** | **13.98** | 14.03 | 14.03 | 14.20 | **13.70** | 16.56 |
N5 told ceiling (RBO told σ 15, h .08): 13.54.

## Against the pre-set criteria
1. **Self-tuning commit share: FAILS.** V1 and V2 mean 14.03 > V0 13.98 (they help only in N1 and N4). Not adopted; V0 stays. V2's loss-weighting ended up equivalent to V1 (averaging).
2. **HARE vs the learning Bayesian (BOCPD) on unseen worlds: MET, narrowly.** V0 13.98 < BOCPD 14.20 (1.5%). Per world: HARE better in N1, N2, N4; BOCPD better in N3, N5.
3. **Not in the criteria but must be reported: the simple blind observer (RBO, fixed σ 15, h .1) is best overall (13.70)** and best in N1, N2, N5 (tied best in N3). Its fixed noise guess (R/20 = 15) equals the true σ in three of five test worlds, so "blind" was effectively well-informed here. That is a property of these worlds, noted, not used to excuse the result. A follow-up with widely varied σ (e.g., 5 and 40) would test it properly — to be planned in advance as its own test.

## Reading
- HARE's clear, repeatable advantage is in **regime-switching worlds** (N4: 20.8 vs 22.4 for both Bayesians), i.e., where surprises switch between real changes and outliers. Elsewhere it is close to but not better than simple Bayesian observers, and worse right after changes.
- The earlier run of wins (M1c) was partly world-specific. Held-out worlds with pre-set criteria corrected that.
