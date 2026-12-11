# M5 FINAL-6 result (run once, Dec 10 2026): spiking bank B1.3 on top; spikes cost nothing

Frozen: m5e-plan-freeze.md. Code: sim/closed_loop/agent18.py, final_m5e.py, results/final_m5e.json.

| Learner | Mean | Calm | U1 | U2 | U3 | U4 | U5 | U6 | U7 | U8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE spiking B1.3** | **15.783** | 7.063 | 9.90 | 16.59 | 17.21 | 22.32 | 8.29 | 22.86 | 12.53 | 16.56 |
| HARE rate bank (same code) | 15.793 | 7.081 | 9.84 | 16.63 | 17.31 | 22.31 | 8.37 | 22.75 | 12.61 | 16.52 |
| HARE spiking B1.2 | 16.021 | 7.549 | 9.92 | 17.73 | 17.98 | 21.77 | 8.27 | 23.03 | 12.41 | 17.08 |
| HARE local bank (M4) | 15.732 | 6.993 | 9.89 | 16.59 | 16.94 | 22.17 | 8.39 | 22.89 | 12.39 | 16.59 |
| BOCPD (strong dev tuning) | 16.123 | 7.155 | 11.00 | 17.33 | 17.83 | 22.26 | 8.59 | 23.05 | 12.31 | 16.62 |
| RBO blind | 19.444 | 13.608 | 10.24 | 26.71 | 23.34 | 25.33 | 9.13 | 22.93 | 15.60 | 22.29 |
| delta .3 | 22.451 | 9.027 | 19.35 | 22.35 | 22.11 | 26.67 | 12.05 | 35.41 | 18.26 | 23.42 |
| RBO told (approx. ceiling) | 16.036 | 8.743 | 10.14 | 17.53 | 16.62 | 22.72 | 8.04 | 22.67 | 12.94 | 17.63 |

## Verdict: ON TOP
- Lowest mean among the non-oracle competitors: 15.783 vs BOCPD 16.123.
- Beats BOCPD in 6/8 (U1, U2, U3, U5, U6, U8). It loses U4 (outliers) by 0.06 and U7 (Laplace) by 0.22.
- Per session: −0.340, 95% CI [−0.410, −0.269], better in 322/480.
- **Cost of spikes vs the identical-code rate bank: −0.010, 95% CI [−0.037, +0.017]. Zero.**
- Calm stretches: 7.06 vs BOCPD 7.16.
- B1.3 vs B1.2 on the same worlds: −0.238 better.

## Summary of the M5 spiking line
B1 tied BOCPD (FINAL-4) → B1.2 narrowly on top (FINAL-5) → B1.3 clearly on top, at no cost relative to the rate bank (FINAL-6). The cost was traced to the histogram-shaped synaptic likelihood. Replacing it with a smooth synaptic bump (centre = unit mean, width = its own spread) removed it.

## Caveats
- Still Poisson counts per trial with idealized divisive inhibition, not millisecond LIF dynamics (rung B2).
- The bump's width tracks a learned per-unit variance. That's a plausible synaptic/dendritic width control, but assumed, not derived from spikes.
- The rate banks keep beating BOCPD on every held-out set so far (FINAL-2 through FINAL-6).

## Pinned (Vincent, Dec 10)
Heavy-tailed noise and outliers recur as the loss pattern (FINAL-3 X7; FINAL-6 U4, U7). It's parked as a known limit for later.
