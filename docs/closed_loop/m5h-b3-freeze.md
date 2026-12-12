# M5h — Rung B3: learned synapses. Dev rounds and freeze (written Dec 11 2026, BEFORE the FINAL-9 run)

FINAL-9 was defined before any B3 dev round: m5h-final9-definition.md.

## What changed vs B2.1 (agent20.run_bank3)
B2.1 set each unit's input synapses directly from its learned mean and spread (a Gaussian bump). In B3 every unit owns a synaptic efficacy vector over the 100 input neurons that is **learned from the input spikes it receives**:
- After each outcome, every live unit: Q ← (1 − 1/c)·Q + (1/c)·D, with c = the unit's own count since recruitment. This is the trial-level fixed point of a Nessler-style Hebbian rule. Q stays normalized (homeostatic scaling).
- D = that outcome's input-spike pattern, spread to neighbouring synapses with a Gaussian of variance a2·2S/c (S = shared learned noise). The spread narrows as the unit matures (heterosynaptic neighbour spread).
- On recruitment, the new unit's synapses are imprinted from the triggering outcome alone (c = 1).
- The LIF circuit (B2.1 high-conductance, frozen settings) uses log(Q·Ni) as weights. The bias width constant comes from the variance of the unit's own synaptic profile.
- Control: the same code path with B2.1's set bumps reproduces B2.1 exactly (max diff 0 with corr "v"; corr "syn" differs trivially).

## Dev rounds (27 dev worlds; B2.1 17.812, calm 7.290, 24/27; B1.3 17.800; BOCPD 18.941)
| Round | Variant | Dev mean | Calm | Wins |
|---|---|---|---|---|
| 28 | A pure Hebbian (no spread) | 22.114 | 13.570 | 5/27 |
| 28 | B spread a2 1 / .5 / 2 | 19.475 / 18.210 / 23.195 | 7.56 / 7.99 / 9.04 | 11 / 19 / 4 |
| 28 | B a1 .3 a2 1; a2 1 floor 1e-2; a2 1 corr v | 20.320; 21.896; 19.508 | | 8; 4; 11 |
| 29 | B a2 .25 / .35 / .7 / .1; a2 .5 floor 1e-9 | 18.509 / 18.263 / 18.580 / 19.842; 18.184 | | 12 / 17 / 16 / 8; 18 |
| 30 | R (spread at use, not at storage) b2 1 / .5 | 18.577 / 18.563 | 8.53 / 9.45 | 13 / 14 |
| 31 | floor 1e-30: B a2 .5 / B a2 1 / R b2 1 / B a2 .7 | **18.194** / 19.469 / 18.601 / 18.548 | 8.005 / 7.61 / 8.61 / 7.78 | **20** / 11 / 15 / 15 |
| 32 | P (default broad profile, ν 10 / 3) on R b2 .5 / B a2 .5 | 18.231 / 18.234 / 18.550 / 18.551 | 7.77 / 8.31 / 7.56 / 7.74 | 19 / 18 / 17 / 17 |

Diagnosis: wide spreads leave fat-tailed fields, so a unit is slow to notice a change. Narrow spreads leave lumpy, multi-peaked fields when a unit has seen only a few outcomes, so an outcome between two lumps looks like a change. The set Gaussian bump avoids both because it imposes a single smooth peak. Floors, spread-at-use and a default-profile prior didn't break the plateau (~18.2, ≈ +0.4 vs B2.1 on dev).

## Frozen (B3)
`agent20.run_bank3(x, lif=B21, a1=0., a2=.5, qmin=1e-30, corr="syn")` with B21 = B2.1's frozen LIF settings (mode 1, G .5, I0 .5, J_IE 12, J_EI 128, sd_ge .3, t_ref 2, ne 50, ni 20, Tw 200). Learner knobs as B1.3/B2.1 (hs .7, ν0 10, htau 300, α .5, T .3).
Honest notes: 22 dev configurations looked at; the top 4 are within 0.05 (noise). Dev predicts a real cost vs B2.1 (~+0.4). Still not spiking: noise and hazard learners, unit mean (readout, recruitment), recruitment rule.
