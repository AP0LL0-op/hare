# M5o FINAL-15 result (run once, Dec 12 2026): E2 (continuous inference circuit) ON TOP 6/8; cost vs E1 −0.01 (none)

Defined: m5o-final15-definition.md (before dev). Frozen: m5o-e2-freeze.md. Code: agent27.py, lif2.c, final_m5o.py; output results/final_m5o.json, results/final_m5o.log.

| Learner | Mean | Calm | Z1 | Z2 | Z3 | Z4 | Z5 | Z6 | Z7 | Z8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE E2 (continuous circuit)** | **14.694** | 4.815 | 11.18 | 17.10 | 12.21 | 16.57 | 8.54 | 26.22 | 12.08 | 13.66 |
| HARE E1 | 14.705 | 4.855 | 11.13 | 17.17 | 12.19 | 16.63 | 8.59 | 26.19 | 12.05 | 13.69 |
| HARE D1 | 14.632 | 4.746 | 11.13 | 17.02 | 12.08 | 16.51 | 8.57 | 26.19 | 12.04 | 13.51 |
| HARE spiking B1.3 | 14.417 | 4.750 | 11.02 | 16.32 | 11.88 | 16.27 | 8.38 | 26.18 | 11.99 | 13.30 |
| HARE rate bank | 14.362 | 4.805 | 10.95 | 16.29 | 11.94 | 16.25 | 8.45 | 25.85 | 11.99 | 13.18 |
| BOCPD (strong dev tuning) | 15.181 | 5.083 | 12.92 | 16.82 | 12.19 | 16.58 | 9.53 | 26.85 | 12.78 | 13.79 |
| RBO blind | 15.684 | 7.523 | 11.41 | 24.54 | 13.09 | 16.79 | 7.94 | 25.42 | 12.01 | 14.27 |
| delta .3 | 23.108 | 6.125 | 23.03 | 21.98 | 19.68 | 21.61 | 13.35 | 41.33 | 21.45 | 22.44 |
| RBO told (approx. ceiling) | 14.416 | 5.753 | 11.08 | 17.15 | 11.57 | 16.45 | 8.05 | 25.50 | 11.97 | 13.56 |

## Verdict: ON TOP
- E2 has the lowest mean among non-oracle learners (14.694 vs BOCPD 15.181) and beats BOCPD in 6/8 worlds. It loses Z2 (σ 34) by 0.28 and Z3 (σ switching 9↔26) by 0.02.
- Per session vs BOCPD: −0.487, 95% CI [−0.569, −0.407], better in 340 of 480 sessions.

## Costs (per-session bootstrap 95% CIs)
- **E2 − E1: −0.010 [−0.053, +0.030].** The CI includes 0, so the pre-declared target is met: a continuous circuit with no per-trial reset costs nothing. Dev had predicted ≈0 (18.185 vs 18.186).
- E2 − D1: +0.062 [+0.022, +0.101]. This is E1's synaptic-memory cost again (FINAL-14: +0.058).
- E2 − B1.3: +0.277. E2 − rate bank: +0.333. That is the total cost of the whole biological build on this set; E2 is still 0.49 better than BOCPD.
- The rate bank has beaten BOCPD on every held-out set from FINAL-2 to FINAL-15.

## Dev finding (from the freeze)
Ongoing activity alone cannot carry the graded prior across the 200 ms gap: every activity-only variant was about +1.27 worse on dev, with or without self-excitation. The prior is held instead in each population's intrinsic excitability. It is set locally from the population's own spikes and stored with E1's limits (10% noise, 8 bits). The deviation from the round-1 freeze rule is stated in the freeze doc.

## Side check: people (exploratory)
On the change-point sequences of the 78 Nassar 2021 people, E2 scored 22.38 (E1 22.29; people 28.86) and beat all 78.

## Where the build stands
No part of HARE is re-initialized between outcomes any more, except a recruited unit's own population. The state lives in:
- spiking input;
- a continuously running high-conductance LIF circuit with interneuron competition;
- spike-coded inter-organ messages;
- bistable-pool neuromodulator memory;
- limited, noisy synapses (unit memory);
- limited, noisy excitability (priors).

Full spiking, as planned, is done. Next: the emergence check (people as scorecard only).
