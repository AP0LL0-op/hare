# M5 — one code path for rate and spiking banks; gap found and closed on dev; FINAL-6 definition (written Dec 10 2026, BEFORE the FINAL-6 run)

## Correction to m5d-gap-research.md
m5d concluded that synaptic storage was not a handicap. That was wrong, an artifact of comparing two separately written code paths (agent16 vs agent15). With one code path (agent18.run_bank1, which reproduces rung A exactly when all spiking switches are off, max diff 0.0), the costs are clean.

## Round 19 (agent18; base = rung A: K5, ν0 10, hs .7, leaky hazard τ 300, ratio-of-sums noise, M4 recruitment)
| Variant | Dev mean | Calm | Wins vs BOCPD |
|---|---|---|---|
| rate bank (all off) | 17.804 | 7.654 | 23/27 |
| + spike input | 17.818 | 7.691 | 23/27 |
| + spike-sampled posterior | 17.802 | 7.491 | 24/27 |
| + synaptic-profile likelihood (histogram of past inputs) | 18.074 | 8.725 | 20/27 |
| full spiking (all three) | 18.011 | 8.534 | 20/27 |
| full spiking, leaky noise learner | 19.043 | 7.972 | 13/27 |
| full spiking, posterior-scaled learning | 18.014 | 8.594 | 20/27 |
| full spiking, Ns 1000 / 100 | 18.014 / 18.141 | — | — |

The whole gap is the histogram-shaped synaptic likelihood (+0.27). Spike input and spike-sampled beliefs are free.

## Round 20: smooth synaptic bump likelihood
Each unit's synapses form a smooth bump centred on its running mean, with width equal to its own predictive spread (minus the input tuning width). This is the standard continuous-attractor / bump arrangement. Likelihood = overlap of the bump with the input spikes.
- + bump only: 17.788.
- **full spiking with bump: 17.800, calm 7.554, 24/27.**
- With Ns 100: 17.949. With ν0 5, hs .5: 17.947.
Leak test passed. The equivalence check still holds after the edge-case guard.

## Frozen (B1.3)
agent18.run_bank1(inp "spikes", lik "bump", post "spikes", Ns 300, α .5, ν0 10, hs .7, htau 300, noise "sums", gain "all", T .3).
Honest note: the bump's width tracks a learned per-unit variance, a scalar the synapses must express. That's plausible (homeostatic/dendritic width control), but it's an assumption, not something the spikes compute.

## FINAL-6 held-out set (seeds 997000+, 60 sessions × 400) — run once
- U1: σ 12, h .06
- U2: σ 38, h .04
- U3: σ switches 15 ↔ 50 every 100 trials, h .05
- U4: σ 25, h .06, 8% uniform outliers throughout
- U5: drift SD 2 + jumps h .02, σ 18
- U6: σ 20, h .14
- U7: Laplace noise scale 18, h .04
- U8: hazard switches .03 ↔ .12 every 120 trials, σ 30

Learners: B1.3 (frozen spiking); rate bank (agent18 all off); B1.2 (M5c frozen); M4; BOCPD strong; RBO blind; delta .3; RBO told (approximate ceiling; U8 uses the average h .075).
"On top" = B1.3 has the lowest mean among B1.3/BOCPD/RBO blind/delta AND beats BOCPD in ≥5/8. Also reported: B1.3 − rate bank (cost of spikes).
