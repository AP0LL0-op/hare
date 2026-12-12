# M5n FINAL-14 result (run once, Dec 12 2026): E1 (unit memory in limited synapses + excitability) ON TOP 7/8; cost vs D1 +0.06

Defined: m5n-final14-definition.md (before dev). Frozen: m5n-e1-freeze.md. Code: agent26.py, final_m5n.py; output results/final_m5n.json, results/final_m5n.log, results/final_m5n_partial.json.

| Learner | Mean | Calm | Y1 | Y2 | Y3 | Y4 | Y5 | Y6 | Y7 | Y8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE E1 (memory in synapses)** | **13.712** | 4.193 | 9.20 | 16.69 | 13.43 | 14.15 | 10.80 | 19.47 | 12.91 | 13.05 |
| HARE D1 | 13.654 | 4.067 | 9.16 | 16.52 | 13.41 | 14.10 | 10.73 | 19.49 | 12.83 | 12.99 |
| HARE C2 | 13.493 | 4.014 | 9.09 | 16.16 | 13.04 | 14.02 | 10.60 | 19.41 | 12.74 | 12.87 |
| HARE spiking B1.3 | 13.412 | 4.098 | 9.05 | 15.96 | 13.01 | 13.96 | 10.51 | 19.30 | 12.76 | 12.76 |
| HARE rate bank | 13.376 | 4.121 | 9.01 | 16.04 | 13.03 | 13.86 | 10.51 | 19.09 | 12.74 | 12.71 |
| BOCPD (strong dev tuning) | 14.116 | 4.293 | 10.44 | 16.15 | 13.46 | 14.65 | 11.19 | 20.74 | 13.16 | 13.13 |
| RBO blind | 14.574 | 6.721 | 9.41 | 21.17 | 15.15 | 14.06 | 10.83 | 19.06 | 12.97 | 13.95 |
| delta .3 | 22.427 | 5.852 | 18.70 | 22.77 | 21.40 | 21.28 | 18.65 | 33.48 | 21.72 | 21.42 |
| RBO told (approx. ceiling) | 13.607 | 5.227 | 9.29 | 16.66 | 13.38 | 14.00 | 10.58 | 18.98 | 12.83 | 13.12 |

## Verdict: ON TOP
- Lowest mean among non-oracle competitors (13.712 vs BOCPD 14.116); beats BOCPD in 7/8 (loses only Y2, σ 30, by 0.54).
- Per session vs BOCPD: −0.404, 95% CI [−0.476, −0.329], better in 336/480.

## Costs
- **E1 − D1: +0.058, 95% CI [+0.018, +0.097]**, small. Dev predicted ≈ +0.04 (18.186 vs 18.149).
- E1 − C2: +0.219 (most of it is D1's continuous memory, +0.16 here). E1 − B1.3: +0.300. Total cost of the whole spiking/biological build vs the rate bank on this set: +0.34; still −0.40 better than BOCPD.
- Dev robustness: harsh synaptic limits (30% plasticity noise, 64 states, floor .01) cost only +0.02 more than mild ones (18.209 vs 18.186).
- The rate bank has beaten BOCPD on every held-out set from FINAL-2 to FINAL-14.

## Side check: people (exploratory)
78 Nassar 2021 people, change-point sequences: E1 22.29 (people 28.86); beats all 78.

## Where the build stands after E1
Every piece of HARE's state is now held in neurons, synapses or excitability with local rules:
- input: tuned spiking population;
- inference: millisecond high-conductance LIF circuit with interneuron competition;
- change signal: fresh-population spikes;
- inter-organ messages: spike-coded;
- neuromodulator memory: continuous millisecond bistable-pool networks;
- unit means, spreads and learning rates: limited, noisy Hebbian/Bayesian synapses;
- priors: excitability;
- recruitment: least-active population reset.

Still not done:
- The inference circuit is re-initialized every outcome window (E2: continuous, priors carried in ongoing activity).
- Synapse shape is assumed Gaussian (D0).
- The organ uses fixed calibrations (log offset, coding ranges).
FINAL-14 is now used.
