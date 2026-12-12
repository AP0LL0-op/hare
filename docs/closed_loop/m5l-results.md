# M5l FINAL-12 result (run once, Dec 11 2026): C2 (spiking neuromodulator organ) ON TOP 8/8; holding the estimates in spikes costs +0.04

Defined: m5l-final12-definition.md (before dev). Frozen: m5l-c2-freeze.md. Code: agent24.py, final_m5l.py; output results/final_m5l.json, results/final_m5l.log.

| Learner | Mean | Calm | V1 | V2 | V3 | V4 | V5 | V6 | V7 | V8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE C2 (spiking NM organ)** | **14.818** | **4.048** | 13.07 | 19.37 | 12.05 | 14.75 | 9.94 | 22.03 | 13.03 | 14.31 |
| HARE C1 | 14.775 | 4.069 | 13.04 | 19.37 | 11.98 | 14.71 | 9.91 | 21.86 | 13.02 | 14.30 |
| HARE B4 | 14.765 | 4.080 | 13.05 | 19.36 | 12.01 | 14.65 | 9.86 | 21.84 | 13.02 | 14.32 |
| HARE spiking B1.3 | 14.745 | 4.093 | 13.01 | 19.30 | 11.91 | 14.62 | 9.77 | 21.91 | 13.09 | 14.35 |
| HARE rate bank | 14.681 | 4.099 | 12.95 | 19.32 | 11.89 | 14.51 | 9.80 | 21.66 | 13.07 | 14.26 |
| BOCPD (strong dev tuning) | 15.547 | 4.414 | 14.53 | 19.48 | 12.61 | 15.26 | 10.40 | 23.22 | 13.98 | 14.90 |
| RBO blind | 15.826 | 6.741 | 13.15 | 25.32 | 13.54 | 14.80 | 10.21 | 21.58 | 13.07 | 14.94 |
| delta .3 | 24.441 | 5.769 | 25.06 | 26.64 | 20.54 | 21.49 | 16.46 | 37.33 | 23.94 | 24.05 |
| RBO told (approx. ceiling) | 14.817 | 5.295 | 13.06 | 19.85 | 12.09 | 14.71 | 9.75 | 21.58 | 13.09 | 14.42 |

## Verdict: ON TOP
- Lowest mean among non-oracle competitors (14.818 vs BOCPD 15.547); beats BOCPD in **8/8**.
- Per session vs BOCPD: −0.729, 95% CI [−0.790, −0.664], better in 412/480. Equal to the told-noise, told-hazard RBO (14.817).

## Costs (each step of the spiking build, on this set)
- C2 − C1 (estimates in activity instead of stored numbers): **+0.043, 95% CI [+0.010, +0.080]**, small but not zero. Dev predicted +0.04.
- C2 − B4: +0.053 [+0.023, +0.087]. C2 − B1.3: +0.073 [+0.039, +0.112].
- Total cost of everything spiking so far vs the plain rate bank: +0.14 on this set; HARE C2 still beats BOCPD by 0.73.
- The rate bank has beaten BOCPD on every held-out set from FINAL-2 to FINAL-12.

## Side check: people (exploratory)
78 Nassar 2021 people, change-point sequences: C2 22.18 (people 28.86); beats all 78.

## What it means
- HARE's two learned world statistics (how often the world changes, how noisy it is) are now held as the tonic firing of two neuromodulator-like integrator populations. They are re-read from their own spikes every trial and broadcast as those same spikes. HARE stays on top on unseen worlds.
- Price: a small, real cost from spike-count diffusion of the stored values, shrinking with neurons × seconds of activity. And a known fine-tuning problem: the integrators must be tuned to well under 1% (0.5% runaway was catastrophic on dev).

## Spiking status after C2
Spiking: input, unit competition through interneurons (high-conductance LIF), change signal, inter-organ messages, neuromodulator state (hazard + noise), unit recruitment.
Not yet: each unit's running mean/spread (readout + synapse setting); synapse learning (learned synapses cost ~0.2); robust (self-tuning) integrators.
FINAL-12 is now used.
