# M5g — Rung B2.1: LIF in a high-conductance state. Dev rounds and freeze (written Dec 10 2026, BEFORE the FINAL-8 run)

FINAL-8 was defined before any B2.1 dev round: m5g-final8-definition.md.

## Why
B2 (FINAL-7) lost +0.08 to B1.3 because current-based LIF fires roughly threshold-linearly and can't copy a softmax. Literature check: Petrovici et al. 2016 (Phys Rev E 94, 042312) show conductance-based LIF neurons under strong background synaptic bombardment (high-conductance state) get a logistic activation function. Logistic ≈ exponential in its low range, which is what a softmax through shared inhibition needs. Architecture otherwise follows Nessler et al. 2013 (priors as excitability, generative model in synaptic weights, WTA through interneurons).

## What changed vs B2 (lif.c mode 1)
- E neurons are conductance-based: dV/dt = gL(0 − V) + gE(t)(E_E − V) + gI(t)(E_I − V) + I_inj, with gL = 1/20 ms, E_E 5, E_I −2, threshold 1.5, reset 1.0, refractory 2 ms (dimensionless voltages).
- Background bombardment: gE = 0.5 + OU fluctuation (SD 0.3, τ 3 ms); gI = 0.5 + interneuron feedback. Total conductance ≈ 1/ms, so the effective membrane time constant is ~1 ms (high-conductance state).
- Interneuron inhibition is a shunting conductance (adds to gI), not a subtracted current.
- Evidence and prior still enter as injected current: I_inj = I0 + G·(log prior + log(1 − hazard) + width constant + synaptic log-likelihood ratio). Interneurons unchanged (current-based LIF).
- Parallel dev bench (b2/benchmp.py) reproduces diag3.bench2 exactly (B2: 17.841 both ways).

## Calibration (proxy on logged dev trials; see b2/calib6–7)
High-conductance settings reach better small-share accuracy than B2 at similar total variation (e.g. TV .039, small-fresh log bias −0.23, log error .187; B2 frozen: .027 / −0.69 / .279).

## Dev rounds (27 dev worlds; B1.3 17.800, calm 7.554, 24/27; B2 17.841, calm 7.817, 21/27; BOCPD 18.941)
| Round | Variant (G .5, sd .3, J_EI 128 unless noted) | hs | Dev mean | Calm | Wins |
|---|---|---|---|---|---|
| 26 | I0 1, J_IE 8 | .7 | 17.854 | 7.328 | 23/27 |
| 26 | I0 1, J_IE 8 | 1.0 | 17.766 | 7.972 | 22/27 |
| 26 | I0 0, J_IE 8, J_EI 32 | .7 | 18.016 | 7.307 | 22/27 |
| 26 | I0 .5, J_IE 8 | .7 | 17.814 | 7.254 | 23/27 |
| 27 | I0 .5, G .4 / G .6 | .7 | 18.042 / 18.194 | | 21 / 20 |
| 27 | I0 .5, J_IE 4 | .7 | 17.849 | 7.240 | 23/27 |
| 27 | **I0 .5, J_IE 12** | .7 | **17.812** | 7.290 | 24/27 |

## Frozen (B2.1)
`agent19.run_bank2(x, hs=.7, lif=dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.))`; other settings LIF0 (ge_bg .5, gi_bg .5, tau_bg 3, E_e 5, E_i −2, theta 1.5, V_reset 1, dt .5, τm 20, τs 5, τie 5, τmi 10, t_count 20). Learner knobs identical to B1.3 (hs .7 — the B2 retune is no longer needed).
Honest notes: 2 calibration sweeps (84 configs) + 8 dev configs looked at; dev differences among the top four are ~0.04 (noise level). Remaining idealizations as in B2 (log-weight synapses set from learned mean/variance; prior bias = log of last spike share; rate-coded noise/hazard learners and recruitment).
