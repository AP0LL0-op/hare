# M5 FINAL-5 result (run once, Dec 10 2026): the revised spiking bank (B1.2) is on top — narrowly

Frozen: m5c-plan-freeze.md. Code: sim/closed_loop/agent16.py (recruit "weight", htau 300), final_m5c.py, results/final_m5c.json.

| Learner | Mean | Calm | V1 | V2 | V3 | V4 | V5 | V6 | V7 | V8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE spiking B1.2** | **15.845** | 6.800 | 10.21 | 19.84 | 15.62 | 18.41 | 10.47 | 23.84 | 13.49 | 14.89 |
| HARE spiking B1 | 16.062 | 7.182 | 10.34 | 20.51 | 15.96 | 18.58 | 10.65 | 23.79 | 13.65 | 15.02 |
| HARE local bank (M4) | 15.596 | 6.286 | 10.16 | 18.79 | 14.99 | 18.62 | 10.59 | 23.66 | 13.48 | 14.47 |
| BOCPD (strong dev tuning) | 15.946 | 6.519 | 10.71 | 19.89 | 15.11 | 18.77 | 11.31 | 23.34 | 13.49 | 14.94 |
| RBO blind | 19.030 | 12.549 | 11.10 | 29.85 | 18.03 | 20.27 | 10.53 | 26.06 | 16.27 | 20.13 |
| delta .3 | 22.785 | 8.401 | 18.40 | 23.73 | 21.89 | 25.36 | 17.75 | 33.16 | 20.26 | 21.72 |
| RBO told (approx. ceiling) | 15.854 | 7.955 | 10.64 | 19.67 | 14.39 | 18.93 | 10.42 | 23.66 | 13.85 | 15.27 |

## Verdict: ON TOP (pre-set criterion met), by a small margin
- Lowest mean among the non-oracle competitors: 15.845 vs BOCPD 15.946.
- Beats BOCPD in 6/8 (V1, V2, V4, V5, V7, V8). V7 is a near-tie (13.49 vs 13.49 at two decimals). It loses V3 (noise switching) and V6 (frequent changes).
- Per session: −0.101, 95% CI [−0.181, −0.021], better in 267/480. The interval excludes zero, but the effect is small.
- Calm stretches are slightly worse than BOCPD (6.80 vs 6.52).
- Improvement over B1 on the same worlds: −0.217 per session.
- Cost of spikes vs the M4 rate bank: +0.249 per session (it was +0.413 for B1 on FINAL-4).
- The M4 rate bank beat BOCPD again here (15.596 vs 15.946). That's its fourth held-out set.

## What changed from B1
- Recruitment by weight (excitability = −log own weight, noisy WTA) instead of by adaptation.
- A slower hazard integrator (τ 300).
- Everything spiking stays: spike-count input, synaptic-profile storage and likelihood, spike-sampled posterior.

## Caveats
- The margin is small. Treat it as "matches to slightly beats BOCPD", not a clear win like the rate bank.
- Still Poisson counts per trial with idealized divisive inhibition, not millisecond LIF dynamics (rung B2).
- A ~0.17–0.25 gap to the rate bank remains, from the synaptic-profile representation. It's unexplained in detail.
