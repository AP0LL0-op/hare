# M5k FINAL-11 result (run once, Dec 11 2026): C1 (recruitment through the circuit) ON TOP 8/8; circuit recruitment costs nothing

Defined: m5k-final11-definition.md (before dev). Frozen: m5k-c1-freeze.md. Code: agent23.py, final_m5k.py; output results/final_m5k.json, results/final_m5k.log.

| Learner | Mean | Calm | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 |
|---|---|---|---|---|---|---|---|---|---|---|
| **HARE C1 (circuit recruitment)** | **15.109** | 4.722 | 9.57 | 18.84 | 13.98 | 18.09 | 7.60 | 27.94 | 11.36 | 13.49 |
| HARE B4 | 15.114 | 4.710 | 9.59 | 18.83 | 13.95 | 18.09 | 7.57 | 27.97 | 11.37 | 13.55 |
| HARE B2.1 | 15.143 | 4.678 | 9.53 | 18.62 | 14.02 | 18.09 | 7.54 | 28.45 | 11.38 | 13.52 |
| HARE spiking B1.3 | 15.070 | 4.714 | 9.50 | 18.59 | 13.87 | 18.07 | 7.35 | 28.36 | 11.36 | 13.47 |
| HARE rate bank | 14.997 | 4.736 | 9.44 | 18.63 | 13.88 | 17.83 | 7.43 | 28.00 | 11.36 | 13.40 |
| BOCPD (strong dev tuning) | 15.854 | 5.156 | 11.34 | 19.67 | 14.35 | 18.74 | 8.36 | 28.33 | 11.87 | 14.17 |
| RBO blind | 16.415 | 7.833 | 9.94 | 28.89 | 15.07 | 17.86 | 6.86 | 27.16 | 11.60 | 13.93 |
| delta .3 | 23.699 | 6.174 | 21.14 | 23.83 | 22.54 | 26.67 | 10.50 | 42.21 | 19.61 | 23.10 |
| RBO told (approx. ceiling) | 15.004 | 5.903 | 9.55 | 19.49 | 13.93 | 17.88 | 7.00 | 27.22 | 11.42 | 13.53 |

## Verdict: ON TOP
- Lowest mean among non-oracle competitors (15.109 vs BOCPD 15.854) and beats BOCPD in **8/8**.
- Per session vs BOCPD: −0.744, 95% CI [−0.808, −0.680], better in 417/480.

## Costs
- C1 − B4: −0.005, 95% CI [−0.034, +0.025] → **picking the unit to recycle by spike counts costs nothing**.
- C1 − B2.1: −0.034 [−0.073, +0.004]. C1 − B1.3: +0.039 [+0.001, +0.078], a small, borderline cost relative to the idealized spiking bank (same size as the LIF cost seen on FINAL-7/8).
- The rate bank still has the lowest mean (14.997) and has beaten BOCPD on every held-out set from FINAL-2 to FINAL-11.

## Side check: people (exploratory)
78 Nassar 2021 people, change-point sequences: C1 22.19 (people 28.86); beats all 78.

## Pupil data check (C3)
- Nassar et al. 2012 (30 people, predictive-inference task with pupil): no public repository found.
- Shirama et al. 2024 (Sci Rep, 27 people, predictive-inference task, hazard .1, pupil): the ethics protocol doesn't allow public sharing; data only by request within a collaboration (corresponding author).
- Filipowicz et al. 2020 (eLife): data public on OSF (osf.io/4ahkx), but it's an auditory two-choice task, not a prediction task. HARE would need adapting.
- → No public predictive-inference pupil dataset found. Options: ask the Nassar or Shirama labs, or adapt HARE to the Filipowicz task.

## Where the spiking build stands (after C1)
Spiking now: input, unit competition through interneurons (high-conductance LIF), change signal, inter-organ messages (NM organ), unit recruitment.
Not yet: the NM organ's internal estimates (leaky traces), each unit's running mean/spread (used for readout and to set synapses), synapse learning (learned synapses cost ~0.2).
FINAL-11 is now used.
