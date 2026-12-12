# M5l — C2: spiking neuromodulator organ. Dev and freeze (written Dec 11 2026, BEFORE the FINAL-12 run)

FINAL-12 was defined before any C2 dev round: m5l-final12-definition.md.

## What C2 changes vs C1 (agent24.run_bank6, nm="int")
In C1 the neuromodulator organ kept its hazard and noise estimates as stored numbers (leaky averages). In C2 they live in neural activity. Two integrator populations (n_int neurons, ≤ 8 Hz) hold the hazard (NE-like) and the log noise level (ACh-like) as tonic firing. Persistence comes from recurrent self-excitation: each trial, the population re-reads its own spike count over T_int seconds of activity and re-sets its rate from it, plus input. Inputs: the hazard population gets the phasic change signal (fresh-population share); the noise population gets relative surprise from a spike-coded error population. The broadcast is the integrators' own spikes; HARE decodes H and S from them with 3-trial smoothing. This is the trial-level form of a spiking line attractor / neural integrator (Seung 1996; Koulakov et al. 2002). Finite spikes make the stored values diffuse; eps = recurrent mistuning.
Control: agent24 with C1's settings reproduces C1 exactly (max diff 0).

## Dev (27 dev worlds; C1 17.833, calm 7.323, 23/27; BOCPD 18.941)
| Variant | Dev mean | Calm | Wins |
|---|---|---|---|
| n200, T 1 s | 18.865 | 7.527 | 10/27 |
| n500, T 1 s (tau_r 3 / 1) | 18.320 / 18.264 | 7.35 / 7.46 | 20 / 19 |
| n500, T 3 s | 18.096 | 7.278 | 20/27 |
| n2000, T 1 / 3 / 5 s | 18.049 / 17.951 / 17.902 | 7.39 / 7.31 / 7.25 | 21 / 22 / 22 |
| n2000, T 3 s, tau_r 5 | 17.928 | 7.266 | 23/27 |
| **n5000, T 3 s** | **17.870** | 7.248 | **24/27** |
| n5000, T 5 s | 17.886 | 7.252 | 23/27 |
| robustness (not selected on): n5000 T3, eps −0.005 (leaky) / +0.005 (runaway) | 18.091 / 20.594 | 7.25 / 8.19 | 21 / 3 |

- The cost of holding the estimates in spikes falls with the number of spikes available (neurons × seconds): +1.0 (200 × 1 s) → +0.12 (2000 × 3 s) → +0.04 (5000 × 3 s, within dev noise).
- **Fine-tuning problem (known for neural integrators):** a 0.5% leak costs +0.22; 0.5% runaway excitation is catastrophic (rates saturate). The organ works only if its recurrence is tuned to within well under 1%. Robust-integrator mechanisms (e.g., bistable dendritic units, Koulakov et al. 2002) or homeostatic tuning would be the fix; not tested.

## Frozen (C2)
`agent24.run_bank6(x, lif=B21, syn="set", nm="int", n_int=5000, r_int=8., T_int=3., eps=0., n_nm=500, rmax=10., tau_r=3., rec="spikes", vig=0.)`.
Honest notes: 12 dev configurations (10 for selection, 2 robustness). 5,000 neurons per integrator at ≤ 8 Hz over ~3 s per trial is plausible for human LC (~20–50k neurons) and basal forebrain cholinergic cells, and a 3-s trial matches the helicopter task's pace. It is an assumption. Perfect tuning (eps = 0) is assumed.
