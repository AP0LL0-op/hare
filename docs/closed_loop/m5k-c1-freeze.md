# M5k — C1: recruitment through the circuit. Dev and freeze (written Dec 11 2026, BEFORE the FINAL-11 run)

FINAL-11 was defined before any C1 dev round: m5k-final11-definition.md.

## What C1 changes vs B4 (agent23.run_bank5)
B4 chose which unit to overwrite with a rule: a noisy softmax over −log(unit weight). In C1 the unit population that **fired least** in the trial's 200 ms LIF window is reset and re-imprinted from the current outcome. Ties are broken at random; dead populations have no neurons and fire 0, so they go first. Selection uses only spike counts, which is what a disinhibition/reset circuit can see. Optional ART-style vigilance: recruit only when the fresh population's spike share ≥ vig.
Control: rec "rule", vig 0 reproduces B4 exactly (max diff 0).

## Dev (27 dev worlds; B4 17.796, calm 7.285, 23/27; BOCPD 18.941)
| Variant | Dev mean | Calm | Wins |
|---|---|---|---|
| **C1 least-active, vig 0** | **17.833** | 7.323 | 23/27 |
| C1 least-active, vig .01 / .05 / .2 | 17.919 / 18.415 / 22.015 | 7.35 / 7.49 / 10.48 | 23 / 16 / 3 |
| B4 rule + vig .05 | 18.411 | 7.646 | 16/27 |

- Circuit selection costs ≈ nothing on dev (+0.04, within noise).
- An ART vigilance gate hurts, and the stricter it is, the worse. Opening a new candidate every trial (weighted by the change probability) is better than recruiting only on clear mismatches. It's the run-length logic of BOCPD: every trial could be the start of a new segment.

## Frozen (C1)
`agent23.run_bank5(x, lif=B21, syn="set", nm="spike", n_nm=500, rmax=10., tau_r=3., rec="spikes", vig=0.)` (= B4 + least-active recruitment).
Honest notes: 5 dev configurations; no tuning beyond the vigilance check. Remaining non-spiking parts: the NM organ's internal estimates, each unit's running mean/spread (readout and synapse setting).
