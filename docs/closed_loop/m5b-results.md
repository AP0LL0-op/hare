# M5 FINAL-4 result (run once, Dec 10 2026): the spiking bank TIES BOCPD; the rate banks beat it again

Frozen: m5b-plan-freeze.md. Code: sim/closed_loop/agent16.py, final_m5.py, results/final_m5.json.

| Learner | Mean | Calm | W1 | W2 | W3 | W4 | W5 | W6 | W7 | W8 |
|---|---|---|---|---|---|---|---|---|---|---|
| HARE spiking bank (B1) | 16.487 | 8.378 | 12.40 | 26.17 | 15.16 | 20.31 | 8.88 | 22.17 | 11.58 | 15.24 |
| HARE neural-arith bank (A) | 16.088 | 7.565 | 12.12 | 24.20 | 14.62 | 20.78 | 8.67 | 21.57 | 11.72 | 15.01 |
| HARE local bank (M4) | **16.073** | 7.538 | 12.12 | 24.26 | 14.40 | 20.69 | 8.75 | 21.63 | 11.54 | 15.20 |
| BOCPD (strong dev tuning) | 16.528 | 7.743 | 12.26 | 26.79 | 14.64 | 20.58 | 9.71 | 21.47 | 11.58 | 15.20 |
| RBO blind | 19.203 | 13.297 | 14.66 | 36.76 | 16.49 | 21.93 | 8.14 | 25.96 | 13.22 | 16.46 |
| delta .3 | 22.554 | 8.932 | 19.68 | 28.83 | 23.02 | 22.68 | 13.43 | 30.44 | 18.25 | 24.11 |
| RBO told (approx. ceiling) | 16.311 | 9.051 | 12.74 | 24.69 | 13.94 | 21.07 | 8.24 | 22.20 | 11.96 | 15.65 |

## Verdict for the spiking bank: NOT on top (a tie)
- Mean 16.487 vs BOCPD 16.528. Per session −0.041, 95% CI [−0.140, +0.056], better in 241/480. That's indistinguishable.
- Beats BOCPD in 4/8 (W2, W4, W5, W7). W7 is a tie at two decimals. The criterion needed ≥5.
- Cost of going to spikes vs the M4 local bank: +0.413 per session.
- Biggest losses: W1/W3/W6 (moderate, changing or frequent-change noise) and calm stretches (8.38 vs 7.74).

## What else this run shows
- The rate banks beat BOCPD a third time, on a new held-out set: M4 16.073 and rung A 16.088 vs 16.528. These were extra learners here, not the frozen candidate.
- Rung A's neural approximations (Gaussian likelihood, leaky hazard) again cost ~nothing (+0.015 vs M4).
- The loss comes from the spiking implementation itself, and dev already showed the gap (~0.33) without explaining it. FINAL-4 confirms it's real and ~0.4.

## Open question for B2
The gap isn't spike-count noise (Ns 100–1000 made no difference), the baseline weight, or the histogram-shaped synapses. Remaining suspects:
- the posterior being re-sampled from spikes every trial (multinomial noise feeding back as the next prior);
- the noise learner's per-trial normalization;
- recruitment by adaptation instead of by weight.
Test each on dev, one at a time, before any new held-out set.

(Later correction, see m5e-plan-freeze.md: the histogram-shaped synaptic likelihood WAS the main cost; the earlier diagnostic was confounded by a second code path.)
