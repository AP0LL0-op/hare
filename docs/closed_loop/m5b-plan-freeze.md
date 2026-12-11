# M5 rung B1 — spiking bank: dev rounds, frozen version, FINAL-4 definition (written Dec 10 2026, BEFORE the FINAL-4 run)

## Model (agent16.run_bank_spiking): Poisson spike counts per trial, idealized divisive inhibition
- **Input:** each outcome arrives as Poisson spike counts across 100 tuned input neurons (Gaussian tuning, width 3, ~200 spikes per trial).
- **Storage:** each unit's belief lives only in its synapses W_k (a profile over the input neurons). Its drive is the synapse/input overlap, which approximates a likelihood. Young units blend in a broad component (width from the broadcast noise S), weighted by ν0 pseudo-counts.
- **Prior weights:** stored as excitability gains. Units and a novelty population (flat synapses, gain H) fire Poisson spikes at rates proportional to gain × drive / total. That's divisive inhibition, idealized. Spike shares become the posterior and the next prior. A baseline α keeps silent units alive.
- **Learning:** synapses move toward the input spike profile at rate share/count (plasticity slows with age).
- **Recruitment:** each trial the least-adapted unit (noisy WTA on spike-frequency adaptation) captures the outcome, with weight = novelty share.
- **Broadcasts:** hazard (leaky, τ 100) and noise S (leaky, rate .02).
- **Not yet:** millisecond LIF dynamics. Inhibition is an idealized division. That's rung B2.
- **Checks:** leak test passed. No exact-equivalence check is possible (spike noise). Smoke test: close to rung A on most worlds.

## Dev rounds (27 worlds; strong BOCPD 18.941; rung A Gaussian+leaky 17.804)
- Round 13, Ns {100,300,1000} × ν0 {5,10} × hs {.5,.7}: 18.126–18.352, wins 16–21/27. Spike count barely matters.
- Round 14, input tuning broadened by noise (κ .25/.5/.75): no gain, worse at higher κ. Rejected.
- Round 15, smaller baseline α (.1/.02/.005): no gain. Rejected.
- Diagnostic, smooth Gaussian drive from the synapses' moments: 18.725 overall (better only in the noisiest worlds). So the lumpy synaptic histogram is not the main cost. The remaining ~0.33 gap to rung A is not yet explained.

## Frozen choice
Ns 300, ν0 5, hs .5, α .5, κ 0, no smoothing. Dev 18.126, calm 8.519, 20/27 wins vs BOCPD. This is the lowest dev mean in rounds 13–15.

## FINAL-4 held-out set (seeds 990000+, 60 sessions × 400) — run once
- W1: σ 22, h .05
- W2: σ 50, h .06
- W3: σ switches 8 ↔ 32 every 90 trials, h .07
- W4: σ 18, h .04, 12% uniform outliers throughout
- W5: drift SD 2.5 + jumps h .03, σ 12
- W6: σ 30, h .1
- W7: Laplace noise scale 15, h .05
- W8: hazard switches .02 ↔ .15 every 100 trials, σ 20

Learners: spiking bank (frozen); rung A neural bank (Gaussian + leaky τ 300); M4 local bank; BOCPD strong (h .02, SD 20, a0 20); RBO blind; delta .3; RBO told (approximate ceiling; W8 uses the average h .085).
"On top" = spiking bank has the lowest non-oracle mean AND beats BOCPD in ≥5/8. Also reported: spiking minus M4, which is the cost of going to spikes.
