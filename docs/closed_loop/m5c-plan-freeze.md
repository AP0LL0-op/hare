# M5 rung B1.2 — closing the spiking gap: dev rounds 16–18, freeze, FINAL-5 definition (written Dec 10 2026, BEFORE the FINAL-5 run)

## Round 16: "integrate, don't replace" (agent17) — REJECTED
Hidden log-weights integrate spike-measured evidence instead of being rebuilt from spike shares each trial.
- Exact evidence: 18.345–18.548.
- Noisy evidence: 18.848–19.791.
- Both worse than B1 (18.126).
So the per-trial re-sampling of beliefs from spikes was NOT the cause. B1's resampling with a baseline even helps a little.

## Round 17: one-at-a-time ablation toward rung A (agent16 flags)
- B1 frozen: 18.126.
- One swap at a time: exact posterior 18.407; recruit by weight (M4 excitability) **18.025**; exact input 18.146; noise as ratio of sums 18.276; smooth Gaussian drive 18.431.
- All swaps together: 18.009. All swaps except smooth: 18.183. All swaps with rung-A knobs (ν0 10, hs .7, τ 300): 17.975.
- Recruitment by adaptation cost ~0.1. A slower hazard integrator (τ 300) adds ~0.07. A ~0.17 residual vs rung A (17.804) stays, from the synaptic-profile representation itself.

## Round 18 (recruit by weight, τ 300, Ns 300, α .5)
| ν0 | hs | Mean | Calm | Wins vs BOCPD |
|---|---|---|---|---|
| 5 | .5 | **17.960** | 8.042 | 21/27 |
| 10 | .5 | 17.998 | 7.776 | 22/27 |
| 5 | .7 | 18.031 | 8.576 | 19/27 |
| 10 | .7 | 17.969 | 8.150 | 20/27 |

## Frozen B1.2
agent16.run_bank_spiking(Ns 300, α .5, ν0 5, hs .5, htau 300, recruit "weight"); other flags at their spiking defaults (spike input, spike-sampled posterior, leaky noise learner, synaptic-profile drive). Dev 17.960, 21/27.
Spiking parts kept: input spike counts, synaptic storage, spike-sampled posterior. Recruitment = noisy WTA on −log(own weight), the same local rule as M4.

## FINAL-5 held-out set (seeds 995000+, 60 sessions × 400) — run once
- V1: σ 16, h .05
- V2: σ 42, h .05
- V3: σ switches 10 ↔ 38 every 70 trials, h .06
- V4: σ 22, h .07, 10% uniform outliers in alternating 80-trial blocks
- V5: drift SD 1.5 + jumps h .05, σ 14
- V6: σ 28, h .12
- V7: Student-t (df 5) noise, scale 20, h .05
- V8: σ ramps 12 → 45, h .05

Learners: B1.2 (frozen); B1 (M5b frozen); M4 local bank; BOCPD strong; RBO blind; delta .3; RBO told (approximate ceiling).
"On top" = B1.2 has the lowest mean among B1.2/BOCPD/RBO blind/delta AND beats BOCPD in ≥5/8. Also reported: B1.2 − M4 (cost of spikes) and B1.2 − B1.
