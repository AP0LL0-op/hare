# M5f FINAL-7 result (run once, Dec 10 2026): rung B2 (LIF + interneurons) — lowest mean, but NOT on top by the pre-set rule; LIF costs a little

Frozen: m5f-b2-plan-freeze.md. Code: sim/closed_loop/lif.c, agent19.py, final_m5f.py; output results/final_m5f.json, results/final_m5f.log.

| Learner | Mean | Calm | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 | Q8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE B2 (LIF + interneurons)** | **16.116** | 5.825 | 11.20 | 21.89 | 14.70 | 16.55 | 8.24 | 26.91 | 13.22 | 16.22 |
| HARE spiking B1.3 | 16.032 | 5.523 | 11.18 | 21.90 | 14.37 | 16.50 | 7.69 | 27.33 | 13.07 | 16.21 |
| HARE rate bank (agent18 off) | 15.976 | 5.592 | 11.09 | 21.91 | 14.40 | 16.48 | 7.85 | 26.82 | 13.12 | 16.13 |
| BOCPD (strong dev tuning) | 16.431 | 5.742 | 12.89 | 21.75 | 14.91 | 16.52 | 8.37 | 27.87 | 12.95 | 16.19 |
| RBO blind | 17.624 | 9.338 | 11.43 | 25.69 | 19.53 | 18.11 | 7.14 | 26.20 | 14.57 | 18.32 |
| delta .3 | 24.161 | 7.066 | 23.83 | 30.17 | 21.50 | 22.08 | 8.91 | 42.28 | 19.39 | 25.13 |
| RBO told (approx. ceiling) | 16.122 | 7.014 | 11.18 | 22.23 | 14.97 | 16.85 | 7.36 | 26.29 | 13.15 | 16.96 |

## Verdict against the pre-set rule: NOT on top
- Lowest mean among non-oracle competitors: yes (16.116 vs BOCPD 16.431).
- Beats BOCPD in ≥ 5/8: no, 4/8 (Q1, Q3, Q5, Q6). Losses: Q2 (σ 30) by 0.14, Q4 (outliers) by 0.03, Q7 (t-noise) by 0.27, Q8 (hazard switch) by 0.03. Two of the four are near ties.
- Per session vs BOCPD: −0.315, 95% CI [−0.389, −0.243], better in 289/480. So it is reliably better on average; it fails the win-count part only.
- B2's mean equals the told-noise, told-hazard RBO (16.12).

## Cost of the LIF dynamics (not zero this time)
- B2 − B1.3: +0.084, 95% CI [+0.043, +0.124] (better in 206/480).
- B2 − rate bank: +0.140, 95% CI [+0.107, +0.172].
- Largest costs: Q5 drift (+0.55 vs B1.3) and calm stretches (5.83 vs 5.52). Expected from dev: hazard scale was raised to 1.0 to offset compressed top shares, which makes the learner switch more readily in calm/drift stretches.
- For reference, B1.3 beat BOCPD in 5/8 here and the rate bank in 6/8. The rate bank has now beaten BOCPD on every held-out set from FINAL-2 to FINAL-7.

## What it means
- A posterior computed by real millisecond LIF dynamics, with normalization coming only from an interneuron loop, still beats a dev-tuned BOCPD on average across unseen worlds. That part of the claim held.
- The idealized softmax wasn't free to replace. Threshold-linear LIF firing can't match a softmax over its full range: settings that keep small shares accurate (needed by the hazard learner) compress the large ones, and vice versa. The hs retune only partly compensates.
- Heavy tails (Q7) remain a loss for every HARE version, consistent with the pinned outlier pattern.

## Leads (not tested)
1. A transfer function closer to exponential at the population level (e.g. exponential-escape / stochastic SRM neurons as in Nessler et al. 2013, or recurrent excitation per population), instead of retuning hs.
2. Let the hazard learner read a separately calibrated fresh-population rate, so small-share accuracy and top-share sharpness stop trading off.
3. Heavy-tailed bump / commit check (pinned).

FINAL-7 is now used. Any further B2 dev rounds need a new held-out set.
