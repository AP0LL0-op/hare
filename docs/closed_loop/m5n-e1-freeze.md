# M5n — E1: each unit's memory in synapses and excitability. Dev and freeze (written Dec 12 2026, BEFORE the FINAL-14 run)

FINAL-14 was defined before any E1 dev round: m5n-final14-definition.md. Design background: m5n-e1-feasibility.md (bump attractor rejected).

## What E1 changes vs D1 (agent26.run_bank8, mem="syn")
The last stored numbers inside HARE's units become synaptic and intrinsic state with local update rules:
- Running mean = centroid of the unit's synaptic field Qm. Qm learns by Hebbian averaging of the input spike pattern: Qm ← (1−u)Qm + u·pattern.
- Spread = the field's second moment minus the input tuning width.
- Learning rate = per-unit synaptic uncertainty u (Bayesian synapse): u ← u/(1+u), with a floor; recruitment resets u = 1 and imprints Qm in one shot.
- Prior weight = intrinsic excitability (unchanged).
- Realistic synaptic limits: plasticity noise (each synapse's update ×(1 + noise·N(0,1))), finite resolution (2^bits discrete states per synapse, stochastic rounding), uncertainty floor.
Control: mem="num" reproduces D1 exactly (max diff 0).

## Dev (27 dev worlds; D1 18.149, calm 7.541, 19/27; BOCPD 18.941)
| Variant | Dev mean | Calm | Wins |
|---|---|---|---|
| E1 exact synapses (no limits) | 18.079 | 7.359 | 20/27 |
| **E1 mild realistic (noise 10%, 8 bits = 256 states, uncertainty floor .005)** | **18.186** | 7.476 | 19/27 |
| E1 harsh (noise 30%, 6 bits, floor .01) | robustness only; reported in results | | |

Pre-declared rule (written before running): freeze "mild realistic" unless it is > 0.3 worse than "exact". It is +0.107 → frozen.

## Frozen (E1)
D1 settings + `mem="syn", noise_p=.1, bits=8, u_min=.005` (qmax .2).
Honest notes: 3 dev configs, no tuning of the limits; the limits were chosen as plausible, not optimized. 256 states per synapse and 10% plasticity noise are assumptions in the range discussed for real synapses; the floor caps a unit's effective memory at ~200 outcomes. Remaining non-continuous structure: HARE's inference resets its LIF state each trial (E2).
