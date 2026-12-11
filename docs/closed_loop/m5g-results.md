# M5g FINAL-8 result (run once, Dec 10 2026): B2.1 (high-conductance LIF) ON TOP, but the LIF cost vs B1.3 did not shrink

Defined: m5g-final8-definition.md (before dev). Frozen: m5g-b21-freeze.md. Code: lif.c (mode 1), agent19.py, final_m5g.py; output results/final_m5g.json, results/final_m5g.log.

| Learner | Mean | Calm | P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE B2.1 (high-conductance LIF)** | **15.160** | **5.083** | 5.68 | 22.71 | 14.38 | 16.67 | 8.64 | 21.86 | 12.83 | 18.52 |
| HARE B2 (LIF, FINAL-7 frozen) | 15.164 | 5.411 | 5.68 | 23.02 | 14.50 | 16.54 | 8.65 | 21.58 | 12.95 | 18.38 |
| HARE spiking B1.3 | 15.080 | 5.139 | 5.65 | 22.67 | 14.34 | 16.54 | 8.54 | 21.69 | 12.83 | 18.39 |
| HARE rate bank (agent18 off) | 15.091 | 5.188 | 5.62 | 22.84 | 14.42 | 16.46 | 8.57 | 21.66 | 12.87 | 18.29 |
| BOCPD (strong dev tuning) | 15.861 | 5.619 | 7.34 | 24.69 | 14.90 | 16.91 | 9.60 | 21.53 | 13.14 | 18.77 |
| RBO blind | 17.327 | 9.660 | 6.11 | 33.47 | 18.10 | 17.16 | 8.44 | 23.29 | 13.33 | 18.72 |
| delta .3 | 23.292 | 6.957 | 13.44 | 27.63 | 22.14 | 24.46 | 15.19 | 31.85 | 22.18 | 29.45 |
| RBO told (approx. ceiling) | 15.242 | 6.579 | 5.77 | 23.31 | 14.70 | 16.65 | 8.38 | 21.74 | 13.02 | 18.38 |

## Verdict: ON TOP
- Lowest mean among non-oracle competitors (15.160 vs BOCPD 15.861) and beats BOCPD in 7/8 (loses only P6, σ 25 h .12, by 0.33).
- Per session vs BOCPD: −0.700, 95% CI [−0.785, −0.618], better in 373/480.
- Below the told-noise, told-hazard RBO (15.24).

## The honest part: LIF still costs ~0.08
- B2.1 − B1.3: +0.080, 95% CI [+0.055, +0.106] (better in 175/480). Same size as B2's cost on FINAL-7 (+0.084).
- B2.1 − B2: −0.004, CI [−0.039, +0.030] → no difference in mean on held-out data. The dev gain (17.81 vs 17.84) did not transfer.
- B2.1 − rate bank: +0.070, CI [+0.039, +0.101].
- What did change: calm-stretch error 5.08 vs B2 5.41 (and vs B1.3 5.14), and it no longer needs the hazard retune (hs .7, same as B1.3). So the high-conductance state fixed the calm/hazard side; the remaining cost sits in change response (P4, P6, P8 slightly worse than B1.3).
- FINAL-8 was easier for BOCPD's competitors overall: every HARE version (B2, B1.3, rate bank) also beats BOCPD 7/8 here.

## Where B2/B2.1 stand
- A posterior computed by real millisecond LIF dynamics with only interneuron-loop normalization beats a dev-tuned BOCPD on held-out worlds (FINAL-7: −0.32 mean, 4/8 wins; FINAL-8: −0.70, 7/8).
- Relative to the idealized spiking bank there is a small, consistent cost (~+0.08 per session) on both held-out sets. Not zero, unlike B1.3's spikes.
- The architecture follows Nessler et al. 2013 and the neuron regime follows Petrovici et al. 2016; the part not found in the literature (3 searches, not exhaustive) is this circuit inside a self-calibrating change-point learner whose noise/hazard learners read its output.

## Leads (not tested)
1. Change-response cost: top-share compression at changes. Candidates: per-population recurrent excitation (J_EE, implemented but unexplored), or a longer count window only after a detected surprise.
2. Pinned: heavy-tailed noise (P4 outliers loses to B1.3/rate bank too).
FINAL-8 is now used.
