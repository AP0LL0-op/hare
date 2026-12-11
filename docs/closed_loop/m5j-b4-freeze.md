# M5j — B4: neuromodulator organ on the bus. Dev rounds and freeze (written Dec 11 2026, BEFORE the FINAL-10 run)

FINAL-10 (m5i-final10-definition.md) was defined before the B3.1 sweep and never run. B3.1 failed its stop rule, so FINAL-10 is reassigned to B4: same worlds, seeds and rule, with B4 in B3.1's place. No B4 configuration has seen FINAL-10.

## What B4 is (agent22.run_bank4)
HARE (B2.1 LIF circuit, set synapses) + a **separate neuromodulator organ (NM)** that communicates only through bus messages (Arche layout):
- HARE → bus: change signal pc (fresh-population spike share); relative surprise rel = Σ share·(x − m)² / S_received (error divided by the broadcast noise level); total unit share.
- NM organ: hazard H ← H + (pc − H)/300 (NE-like); expected noise S ← S·(1 + η(rel − ws)) (ACh-like; multiplicative form of the leaky ratio estimator).
- NM → bus: H and S, used by HARE (and, in variant L, by synapses).
- **Spike-coded messages:** every message is a Poisson spike count from a population of n_nm neurons (max 10 Hz, 200 ms window). rel uses a saturating rate code; H is linear on [0, .3]; S is log-coded on [4, 8100]. Receivers smooth with a synaptic trace of tau_r trials.
- Control: NM with B2.1's A/B estimator and exact messages reproduces B2.1 exactly (max diff 0).

## Dev rounds (27 dev worlds; B2.1 17.812, calm 7.290, 24/27; BOCPD 18.941)
| Variant | Dev mean | Calm | Wins |
|---|---|---|---|
| M exact messages (multiplicative S) | 17.790 | 7.375 | 23/27 |
| M spike n50, tau 1 / tau 5 | 18.710 / 18.236 | 7.22 / 7.28 | 13 / 18 |
| M spike n20 r5 tau 5 | 18.740 | 7.124 | 13/27 |
| M spike n100 tau 5 | 18.012 | 7.276 | 20/27 |
| M spike n200, tau 1 / 3 / 5 | 17.987 / 17.935 / 17.934 | 7.37 / 7.31 / 7.29 | 22 / 24 / 24 |
| **M spike n500, tau 3** | **17.796** | 7.285 | 23/27 |
| L learned synapses + noise-broadcast width floor b1 .25 / .5 / 1 / (a2 .25, b1 1) | 18.595 / 19.266 / 21.318 / 20.360 | 7.11 / **6.82** / 7.36 / 6.93 | 17 / 10 / 6 / 8 |

- Splitting the learners into a separate organ costs nothing (17.790).
- Spike-coded neuromodulator messages cost in proportion to how few neurons carry them: +0.9 (50 neurons, no smoothing) → +0.18 (200) → ≈ 0 (500, 3-trial smoothing).
- L fails its rule (needed ≤ 18.003). The width floor makes calm stretches better than any version so far (6.82) but slows change detection badly. Learned synapses are closed for now.

## Frozen (B4)
`agent22.run_bank4(x, lif=B21, syn="set", nm="spike", n_nm=500, rmax=10., tau_r=3.)`; other settings default (hs .7, htau 300, eta .02, Hmax .3, S log range [4, 8100], ν0 10, α .5, T .3). B21 = B2.1's frozen LIF settings.
Honest notes: 13 dev configurations; n500 tau3 vs B2.1 is within dev noise. 500 neurons at ≤10 Hz is a plausible size for a small neuromodulatory nucleus (rat locus coeruleus ≈ 1,500 neurons per side), but it is an assumption. The NM organ's internal estimates are still leaky traces (rate-coded state); what is spiking is every message between organs.

## FINAL-10 reporting (unchanged rule, B4 in place of B3.1)
On top = lowest mean among B4/BOCPD/RBO blind/delta AND ≥ 5/8 vs BOCPD. Bootstrap CIs: B4 − B2.1 (target: CI includes 0), B4 − B1.3, B4 − B3. Learners: B4, B2.1, B3, B1.3, rate bank, BOCPD, RBO blind, delta .3, RBO told. Side check: H1 people with B4.
