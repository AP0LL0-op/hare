# M5f — Rung B2: millisecond LIF dynamics with inhibitory interneurons. Dev rounds and FINAL-7 definition (written Dec 10 2026, BEFORE the FINAL-7 run)

## What B2 changes
B1.3 computed the posterior exactly (softmax) and then drew Poisson spike counts from it. B2 removes the exact step. Each trial runs a 200 ms window of leaky integrate-and-fire (LIF) dynamics (dt 0.5 ms, `lif.c`):
- K = 5 unit populations + 1 "fresh change" population, 50 LIF excitatory neurons each (τm 20 ms, refractory 2 ms, membrane noise).
- One shared pool of 20 LIF inhibitory interneurons (τm 10 ms). E → I and I → E are all-to-all (synaptic τ 5 ms). Normalization/competition comes only from this loop.
- The outcome arrives as the same 200 tuned input spikes as B1.3, at random times in the window. Synapse input i → unit k = log of the unit's Gaussian bump (centre = unit mean, width = its own predictive spread √v) relative to uniform. Scaled by the expected input count, the steady synaptic current is the unit's log-likelihood ratio.
- Tonic bias: log prior weight + log(1 − hazard) + own-width constant σin²/2v. Fresh population: log hazard, no tuned synapses.
- Posterior = spike counts from 20 ms on (+ α 0.5 baseline). Everything else (noise learner, hazard learner, unit learning, M4 recruitment) is agent18 unchanged. Code: `agent19.run_bank2`. With post "spikes" it reproduces B1.3 exactly (max diff 0).

## Calibration (proxy: LIF shares vs exact posterior on logged dev trials)
- Round 1 (weak drive): fails. When an outcome is far from every unit, every drive is below threshold, nothing fires, and the α baseline makes the shares near-uniform (exact fresh share ≈ 1 → LIF 0.3).
- Round 2–3 (strong drive, strong E→I): total-variation error 0.021, better than B1.3's own Poisson sampling (0.032).
- But dev round 21 with those settings: 18.74 (B1.3 17.80). The threshold-linear LIF crushes small shares (exact fresh 0.01–0.1 → LIF ~0.002). The hazard learner then learns too low a hazard, which feeds back.
- Round 4–5: softer settings (lower gain, more noise) keep the small shares unbiased but compress the top shares (exact 0.95 → LIF 0.90). LIF can't match softmax over the whole range; it's a trade-off.

## Dev rounds (27 dev worlds; B1.3 17.800, 24/27; BOCPD dev 18.941)
| Round | Variant | Dev mean | Calm | Wins |
|---|---|---|---|---|
| 21 | strong E→I, G .5, I0 3.5, J_IE 60, J_EI 128, Tw 200 | 18.742 | 8.233 | 14/27 |
| 22 | G .35, σ .6, I0 5, J_IE 150 | 18.175 | 7.413 | 20/27 |
| 23 | G .45, σ .6, I0 5 | 18.048 | 7.399 | 21/27 |
| 23 | same, hs .5 | 18.554 | 7.151 | 16/27 |
| 24 | G .45, hs .85 / Tw 100 / ne 100 | 17.916 / 18.231 / 18.014 | | 22 / 20 / 21 |
| 24 | **G .45, hs 1.0** | **17.841** | 7.817 | 21/27 |
| 25 | hs 1.2 / 1.4 / ne 100 + hs 1.0 / G .5 I0 6.5 hs 1.0 | 17.868 / 17.975 / 17.849 / 17.885 | | 21 / 20 / 21 / 21 |

Raising the hazard scale compensates for the compressed top shares (faster switching), at a calm-stretch cost (7.82 vs B1.3 7.55).

## Frozen (B2)
`agent19.run_bank2(x, hs=1.0, lif=dict(G=.45, sigma=.6, I0=5., J_IE=150., J_EI=128., Tw=200., ne=50, ni=20, I0_i=0.))`, other LIF settings as `LIF0` (dt .5, τm 20, τs 5, τie 5, τmi 10, t_count 20, t_ref 2), K 5, ν0 10, htau 300, α .5, T .3.

Honest notes before FINAL-7:
- ~25 dev configurations plus 5 calibration sweeps were looked at. Dev overstates; FINAL-7 is the clean test.
- One learner knob changed vs B1.3 (hs .7 → 1.0) to compensate for the LIF transfer function.
- Still idealized: log-weight synapses are set from the unit's learned mean/variance (not learned by STDP); prior weight enters as a tonic bias = log of last trial's spike share; noise/hazard learners and recruitment stay rate-coded.

## FINAL-7 held-out set (seeds 998000+, 60 sessions × 400) — run once
- Q1: σ 8, h .08
- Q2: σ 30, h .10
- Q3: σ ramps 10 → 45 linearly over the session, h .05
- Q4: σ 20, h .05, 5% uniform outliers
- Q5: drift SD 3 + jumps h .01, σ 15
- Q6: σ 15, h .20
- Q7: Student-t noise (df 3, scale 15), h .05
- Q8: hazard switches .02 ↔ .15 every 100 trials, σ 22

Learners: B2 (frozen); B1.3 (FINAL-6 frozen); rate bank (agent18 all off); BOCPD (same strong dev tuning as FINAL-6); RBO blind; delta .3; RBO told (approximate ceiling: Q3 uses true σ per trial; Q8 uses the average h .085).
"On top" = B2 has the lowest mean among B2/BOCPD/RBO blind/delta AND beats BOCPD in ≥ 5/8. Also reported: B2 − B1.3 (cost of LIF dynamics) and B2 − rate bank, per-session bootstrap 95% CIs.
