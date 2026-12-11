# M1e results — far-from-guess noise levels (Dec 10 2026)
Plan written before running: m1e-plan.md. Knobs frozen from M1d. Code: sim/closed_loop/run5.py. Leak tests passed.

| world | HARE V0 | BOCPD (learns noise) | RBO blind (guess σ 15) | delta | RBO told (ceiling) |
|---|---|---|---|---|---|
| F1 σ5 h.05 | **6.88** | 7.09 | 7.01 | 9.29 | 6.48 |
| F2 σ5 h.15 | **17.87** | 17.98 | 17.97 | 21.23 | 16.95 |
| F3 σ40 h.05 | 21.65 | **20.69** | 28.59 | 26.06 | 19.12 |
| F4 σ40 h.15 | **33.90** | 39.68 | 37.49 | 35.78 | 32.37 |
| F5 σ switch 5↔40, h.08 | 19.31 | **17.81** | 20.84 | 20.80 | 16.25 |
| **mean** | **19.92** | 20.65 | 22.38 | 22.63 | 18.23 |

## Against the pre-set predictions
1. HARE V0 < RBO blind on mean: **MET** (19.92 vs 22.38). The blind observer's M1d lead came from its guess matching the true noise; when the guess is wrong it degrades badly (σ 40: 28.6).
2. HARE V0 < BOCPD on mean: **MET** (19.92 vs 20.65, 3.5%). HARE better in F1, F2, F4; BOCPD better in F3 and F5.
3. Distance to the told ceiling: HARE 9% above it on average (19.92 vs 18.23).

## Weakness found
Stable-period tracking at high noise: HARE's error long after a change is much worse than BOCPD's (σ 40: 14.7 vs 9.0; noise-switch world: 12.8 vs 5.8). Likely causes: the noise learner's fixed forgetting (.015) and/or the τ dynamics not settling enough when noise is high. This is the next thing to fix (with its own plan and held-out worlds).

## Combined reading (M1c–M1e)
- On unseen worlds with frozen knobs, HARE beats the learning Bayesian (BOCPD) on average in both held-out sets (M1d 13.98 vs 14.20; M1e 19.92 vs 20.65) — modest margins.
- It beats a fixed-guess Bayesian whenever the guess is wrong; loses to it when the guess happens to be right.
- Clearest wins: regime-switching worlds and high-noise frequent-change worlds. Clearest weakness: settling in long stable stretches at high noise; recovery right after changes vs the told ceiling.
