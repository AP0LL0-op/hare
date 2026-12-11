# M5j FINAL-10 result (run once, Dec 11 2026): B4 (neuromodulator organ, spike-coded messages) ON TOP; messaging costs nothing

Defined: m5i-final10-definition.md (before any B3.1/B4 dev). Frozen: m5j-b4-freeze.md. Code: agent22.py, final_m5i.py; output results/final_m5i.json, results/final_m5i.log.

| Learner | Mean | Calm | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE B4 (NM organ, spike messages)** | **13.855** | **3.895** | 8.82 | 21.05 | 10.71 | 14.86 | 10.02 | 22.36 | 9.34 | 13.69 |
| HARE B3 (learned synapses) | 14.078 | 4.176 | 8.86 | 21.31 | 11.00 | 15.63 | 10.08 | 22.42 | 9.47 | 13.85 |
| HARE B2.1 | 13.889 | 3.916 | 8.83 | 21.20 | 10.73 | 14.87 | 9.99 | 22.36 | 9.36 | 13.77 |
| HARE spiking B1.3 | 13.867 | 3.984 | 8.77 | 21.09 | 10.73 | 14.88 | 9.94 | 22.46 | 9.37 | 13.70 |
| HARE rate bank | 13.809 | 4.019 | 8.74 | 21.09 | 10.81 | 14.84 | 9.94 | 22.00 | 9.37 | 13.67 |
| BOCPD (strong dev tuning) | 14.544 | 4.193 | 9.89 | 20.93 | 11.50 | 15.18 | 10.58 | 24.48 | 9.88 | 13.91 |
| RBO blind | 14.769 | 6.428 | 9.20 | 24.26 | 11.74 | 15.53 | 10.18 | 22.30 | 9.75 | 15.21 |
| delta .3 | 23.163 | 5.603 | 17.44 | 30.44 | 19.63 | 20.82 | 18.06 | 39.42 | 17.43 | 22.06 |
| RBO told (approx. ceiling) | 13.948 | 5.190 | 9.07 | 21.39 | 10.48 | 15.15 | 10.01 | 21.86 | 9.58 | 14.04 |

## Verdict: ON TOP
- Lowest mean among non-oracle competitors (13.855 vs BOCPD 14.544); beats BOCPD in 7/8 (loses only S2, σ 28 h .10, by 0.12).
- Per session vs BOCPD: −0.689, 95% CI [−0.764, −0.618], better in 388/480. Below the told-noise, told-hazard RBO (13.95).

## Cost of the organ split + spike messages
- B4 − B2.1: −0.033, 95% CI [−0.063, −0.004] (better in 256/480). No cost; nominally slightly better (the multiplicative noise estimator), but the margin is tiny.
- B4 − B1.3: −0.011, CI [−0.046, +0.023]. Indistinguishable from the idealized spiking bank. On this set, the LIF cost seen on FINAL-7/8 (+0.08) does not show.
- B4 − B3: −0.222 [−0.280, −0.168]. The learned-synapse cost reproduces (B3 6/8 here).
- Every HARE version except B3 beat BOCPD 7/8 here; the rate bank has the lowest mean overall (13.81). The rate bank has beaten BOCPD on every held-out set from FINAL-2 to FINAL-10.

## Side check: people (exploratory, H1 rerun)
On the 78 Nassar 2021 people's change-point sequences: B4 22.14 (B2.1 22.53, B3 22.41, people 28.86). It beats all 78 people.

## What it means
- First two-organ test of the Arche layout: HARE plus a noradrenaline/acetylcholine-like organ that learns the change rate and noise level. They talk only through spike-coded bus messages from 500 neurons at ≤10 Hz, with 3-trial receiver smoothing. Nothing is lost against the single-organ version, and it is on top on unseen worlds.
- Message size matters on dev: 50 neurons cost +0.4 to +0.9; 200 cost +0.12 to +0.18; 500 cost ≈ 0.
- Still not spiking: the NM organ's internal estimates (leaky traces), unit means/readout, recruitment rule, synapses (set from local traces; learned synapses cost +0.2).

## Next options
1. Make the NM organ's internal state spiking (persistent activity / slow integrator populations).
2. Recruitment from the circuit (fresh population takes over the weakest unit).
3. Human error-pattern test (Vincent's criterion once learning is spiking).
4. Pinned: outliers/heavy tails; learned-synapse width (calm vs change trade-off).
FINAL-10 is now used.
