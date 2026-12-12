# M5m — D1: continuous millisecond LIF memory for the neuromodulator organ. Feasibility, dev, freeze (written Dec 12 2026, BEFORE the FINAL-13 run)

FINAL-13 was defined before any D1 dev round: m5m-final13-definition.md.

## What D1 changes vs C2 (agent25.run_bank7, nm="pools"; kernel nmpool.c)
C2 held hazard and noise in integrator populations simplified to trial level (re-read own spike count once per trial). D1 replaces each with a network that runs continuously at 1 ms: P pools × 40 LIF neurons. Each pool has saturating slow (NMDA-like, 100 ms) self-excitation, so it is bistable: up ~45 Hz, down ~0 Hz. State (membranes, refractory counters, slow traces) persists across trials; each trial = 400 ms of activity. The stored value is the fraction of pools firing (Koulakov-style robust integrator). Input = brief pulses aimed at random pools: excitatory pulses flip a down pool up; long (300 ms) inhibitory pulses flip an up pool down (≈1 flip per pulse). Counts up ~ Poisson(λx), down ~ Poisson(λ(1−x)) give a leaky average of x at rate λ/P.
- Hazard memory: x = change signal / 0.3, λ = P/300.
- Noise memory: x = position of log(e2/ws) + c on [log 4, log 8100], λ = P·0.02 (leaky average of log squared error; c is a calibration offset).
- Broadcast: receivers read the fraction of active pools (smoothed over 3 trials).
Control: agent25 with C2's settings reproduces C2 exactly (max diff 0).

## Feasibility (b2/d1_*.py)
- Pool stability: with J 115, bias 0.40 ± 0.025, noise 0.12, saturation 0.01, n = 40: **zero spontaneous flips over 300 trials at 0, ±0.5% and −5% recurrent mistuning** (C2's integrator: 0.5% leak +0.22 dev error, 0.5% runaway catastrophic). Smaller pools (n = 20) or wider bias spreads drifted.
- Pulses: excitatory 2.0 × 50 ms and inhibitory 4.0 × 300 ms each flip their target pool with probability ≈ 0.9–1.

## Dev (27 dev worlds; C2 17.870, calm 7.248, 24/27; BOCPD 18.941)
| Variant (P pools, 400 ms per trial) | Dev mean | Calm | Wins |
|---|---|---|---|
| P50, c 1.27 (Gaussian Jensen offset) | 18.755 | 7.239 | 13/27 |
| P50, c 0.6 | 18.244 | 7.181 | 17/27 |
| **P50, c 0** | **18.149** | 7.541 | 19/27 |
| P50, c −0.6 | 18.366 | 7.673 | 16/27 |
| P100, c 0.6 | lost (sandbox restart), not rerun | | |

The noise memory's log-average needed recalibration. The theoretical Gaussian offset (1.27) overestimates the noise, probably because the unit-weighted squared error isn't a χ²₁ variable.

## Frozen (D1)
C2 settings + `nm="pools", P_pool=50, n_pool=40, T_pool=400, cJ=0., mis=0.`.
Honest notes: 5 dev configs (4 complete). Dev predicts a cost vs C2 of about +0.28. 100 pools (less coarse memory) was not tested because of time; it is the obvious next lever. Remaining trial-level structure: HARE itself (one 200 ms LIF window per outcome; D2).
