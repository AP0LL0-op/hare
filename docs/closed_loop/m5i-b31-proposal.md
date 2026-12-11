# M5i — B3.1 proposal: keep learned synapses, fix their shape (Dec 11 2026, proposal only — nothing run on held-out data)

## Where the B3 cost actually sits (diagnostic, dev worlds, 81 sessions, b2/diag_fa.py)
| | Fresh share on change trials | Missed changes (<.2) | False alarms on stable trials (>.2) | Error 1–5 after change | Calm error (>20) |
|---|---|---|---|---|---|
| B2.1 (set bump, same code path) | .527 | 39.9% | 2.49% | 15.44 | 7.77 |
| B3 (learned) | .541 | 37.6% | 2.85% | 15.56 | **8.56** |

- Change detection is NOT worse (slightly better). Fat tails were not the problem after the spread was tuned.
- The cost is in calm stretches (+0.8) with a modest rise in false alarms (+14% relative). Lumpy learned fields make the belief hop between units of different ages, so the weighted readout jitters.
- So B3.1 needs one thing: **learned fields that stay single-peaked and smooth while the unit is young**, without widening the tails.

## Literature (Dec 11 search)
- **Co-dependent plasticity (Agnes & Vogels 2024, Nature Neuroscience):** plasticity at a synapse depends on its neighbours. Hebbian LTP comes with heterosynaptic weakening of nearby synapses, and inhibition gates excitatory plasticity. The model produces quick, stable tuning-like weight profiles. → A local "Mexican hat" in synapse space.
- **Heterosynaptic depression is experimentally established:** LTP at clustered spines shrinks nearby unstimulated synapses (structural + functional). This needs potentiation of several neighbouring spines, i.e. a local activity threshold.
- **BTSP (Bittner et al. 2017; Milstein et al. 2021):** one dendritic plateau creates a whole smooth place field in one trial. Weak inputs potentiate and strong ones depress (weight-dependent), so the field saturates rather than growing lumps. → Biological basis for B3's one-shot imprint on recruitment, and for weight-dependent updates.
- **Bayesian synapses (Aitchison et al. 2021):** each synapse's learning rate scales with its own uncertainty. → Close to the default-profile prior already tried (round 32, no gain); low expectation.

## Candidates
1. **B3.1-H (heterosynaptic surround), recommended first.** After each Hebbian deposit, the active synapses potentiate and synapses within a surround ring (distance ~1–2 × the unit's own spread) depress in proportion to the local potentiation. Applied to every update, this suppresses side lumps next to the dominant peak and keeps one smooth bump. Knobs: surround width ratio, depression strength. Fully local (neighbouring synapses on one dendrite).
2. **B3.1-W (weight-dependent, BTSP-like):** updates scale as (target − current weight): weak synapses potentiate, strong ones depress. This caps lumps from single early outcomes. Cheap; can combine with H.
3. **B3.1-D (dendritic bump dynamics):** a few steps of local excitation + shared inhibition among a unit's synapses after each update, so the field settles to one peak at its strongest mode. Strongest shape guarantee, most machinery.
4. **Control D0:** B2.1's parametric bump, argued as a smooth BTSP-style tuning field set by local traces. It is the "accept and move to B4" option.

## Plan (same discipline)
1. Define FINAL-10 (new seeds and world kinds) before any B3.1 dev round.
2. Dev check: calm error and false-alarm rate first (the diagnosed failure), then dev mean. Broad: H, W, H+W, D (2–3 settings each). Then dial in on the best one or two.
3. Freeze; run FINAL-10 once. Report B3.1 − B2.1 (target: CI includes 0), B3.1 − B3, on-top verdict, and the H1 people side check.
4. If nothing closes ≥ half of the +0.19, recommend D0 and move to B4 (spiking noise/hazard learners), with the shape assumption stated.

Sources: Agnes & Vogels 2024 (doi 10.1038/s41593-024-01597-4); Bittner et al. 2017 (Science 357:1033); Milstein et al. 2021 (eLife 73046); Aitchison et al. 2021 (Nat Neurosci 24:565); heterosynaptic structural depression (eScholarship qt25q925m0).
