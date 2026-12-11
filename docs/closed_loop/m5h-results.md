# M5h FINAL-9 result (run once, Dec 11 2026): B3 (learned synapses) — lowest mean, NOT on top (4/8); learned synapses cost +0.19 vs B2.1

Defined: m5h-final9-definition.md (before dev). Frozen: m5h-b3-freeze.md. Code: agent20.py, final_m5h.py; output results/final_m5h.json, results/final_m5h.log.

| Learner | Mean | Calm | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE B3 (learned synapses)** | **14.625** | 4.970 | 9.62 | 21.56 | 11.86 | 15.93 | 7.87 | 24.01 | 12.75 | 13.40 |
| HARE B2.1 (set synapses) | 14.434 | 4.636 | 9.58 | 21.23 | 11.50 | 15.37 | 7.84 | 24.01 | 12.50 | 13.43 |
| HARE spiking B1.3 | 14.374 | 4.702 | 9.53 | 21.20 | 11.51 | 15.32 | 7.68 | 23.93 | 12.53 | 13.29 |
| HARE rate bank | 14.365 | 4.775 | 9.49 | 21.24 | 11.64 | 15.20 | 7.74 | 23.79 | 12.56 | 13.27 |
| BOCPD (strong dev tuning) | 14.968 | 4.949 | 11.02 | 21.63 | 11.65 | 15.72 | 9.01 | 23.96 | 12.68 | 14.07 |
| RBO blind | 15.632 | 7.902 | 9.84 | 27.82 | 13.33 | 15.63 | 7.32 | 23.85 | 13.33 | 13.93 |
| delta .3 | 22.667 | 6.259 | 19.74 | 27.90 | 18.99 | 22.59 | 12.62 | 36.34 | 20.21 | 22.95 |
| RBO told (approx. ceiling) | 14.396 | 6.010 | 9.68 | 21.87 | 11.02 | 15.45 | 7.38 | 23.58 | 12.66 | 13.53 |

## Verdict against the pre-set rule: NOT on top
- Lowest mean among non-oracle competitors: yes (14.625 vs BOCPD 14.968).
- Beats BOCPD in ≥ 5/8: no, 4/8 (R1, R2, R5, R8). Losses: R3 noise switch (+0.21), R4 outliers (+0.21), R6 h .15 (+0.05), R7 t-noise (+0.07).
- Per session vs BOCPD: −0.343, 95% CI [−0.424, −0.260], better in 316/480.

## Cost of learned synapses
- B3 − B2.1: **+0.191, 95% CI [+0.141, +0.244]** (better in 180/480). Smaller than dev predicted (+0.38), but clearly not zero.
- B3 − B1.3: +0.251 [+0.202, +0.301]. B3 − rate bank: +0.260 [+0.212, +0.312].
- On this set B2.1 beats BOCPD 7/8, B1.3 and the rate bank 8/8. The rate bank has now beaten BOCPD on every held-out set from FINAL-2 to FINAL-9.
- Largest costs vs B2.1: R4 outliers (+0.56) and R3 noise switch (+0.36). The learned fields didn't help with outliers, contrary to the hope that learned tails might. Calm error is also worse (4.97 vs 4.64).

## Side check: people (exploratory, H1 rerun)
On the 78 Nassar 2021 people's change-point sequences, B3 errs 22.41 (B2.1 22.53, people 28.86) and beats all 78 people. In that world (σ 20, h .125, no outliers) learned synapses cost nothing.

## What it means
- A HARE whose input synapses are learned by a local Hebbian rule, inside a millisecond LIF circuit with interneuron-only normalization, still has the lowest mean error against BOCPD on unseen worlds. It still beats every individual person on the helicopter task. But it fails the win-count rule and costs ~0.19 vs set synapses.
- Why (from dev): a learned field built from a few outcomes is either lumpy (narrow spread → false change alarms) or fat-tailed (wide spread → slow change detection). The set Gaussian bump imposes one smooth peak, which a few samples can't. That shape prior is the cost.

## Leads (not tested)
1. A shape-imposing local mechanism: lateral inhibition between neighbouring synapses or dendritic nonlinearity that keeps one peak (sharpening the learned field around its mode).
2. Slower imprint for young units (more spread at c ≤ 3, narrow quickly after), tuned on noise-switch worlds.
3. Pinned: outliers (R4) remain the worst world for every learned/LIF version.
FINAL-9 is now used.
