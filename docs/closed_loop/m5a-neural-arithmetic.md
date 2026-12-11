# M5 rung A — neural-arithmetic bank (Dec 10 2026, dev worlds only, exploratory)

Code: sim/closed_loop/agent15.py (run_bank_neural), round12.py, results/round12_*.json. Base = M4 frozen bank (K5, ν0 10, hs .7, β 1, T .3). Equivalence (all switches off ≡ M4): max diff 0.0. Leak test passed.

## Swaps tested (each one replaces exact math with something neurons can plausibly do)
| Version | Dev mean | Calm | Wins vs strong BOCPD (18.941) |
|---|---|---|---|
| M4 frozen | 17.777 | 7.757 | 24/27 |
| Gaussian likelihood (no Student-t/lgamma) | 17.830 | 8.264 | 24/27 |
| Leaky-integrator hazard, τ 100 | 17.831 | 7.425 | 24/27 |
| Leaky-integrator hazard, τ 300 | 17.943 | 7.340 | 24/27 |
| Gaussian + leaky τ 300 | 17.804 | 7.654 | 23/27 |
| + neural noise ε .02 | 17.843 | 7.816 | 23/27 |
| + neural noise ε .05 | 18.032 | 8.322 | 20/27 |
| + neural noise ε .1 | 18.485 | 9.441 | 13/27 |
| + neural noise ε .2 | 19.623 | 11.502 | 7/27 |

Neural noise ε: each trial, every unit's mean gets N(0, ε·σ_learned) added, a random walk, which is harsh. Every weight is multiplied by exp(N(0, ε)).

## Reading
- Removing the Student-t (Gaussian likelihood) and the exact counter (leaky hazard) together costs +0.03 on dev. The approximations are fine.
- Noise tolerance: up to ~5% per-trial noise on stored values it still beats BOCPD's dev mean clearly. At 10% it still beats it on the mean, but wins only 13/27 worlds. At 20% it breaks.
- So the spiking version needs stored values precise to within a few percent per trial. That points to population codes (many neurons per value) or slow synaptic storage, not single noisy neurons.
- Not a held-out test. These are dev-only engineering checks before rung B (spiking).
