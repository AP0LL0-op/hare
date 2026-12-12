# M5n — E1 feasibility: holding each unit's running average in spiking activity (Dec 12 2026, exploratory, no held-out data)

Goal: remove the last stored numbers inside HARE (each unit's running mean m, spread SS, age c, prior weight w).

## Tried: bump attractor per unit (bump.c, b2/e1_feas*.py)
A line of 100 position-tuned LIF populations with local recurrent excitation, global inhibition and saturating slow (NMDA-like) synapses. One persistent bump, whose position is the unit's mean. Input from the outcome pulls the bump.
- Holding: works for Je 80, Ji 60, b0 .6. Drift per trial SD 0.78 (8 neurons/position), 0.50 (16); a random walk of about 5 units over 100 trials. Comparable to the precision a mature unit needs (σ/√c), so not free.
- Moving: the fraction moved toward an outcome saturates (≤ 0.55 even at gain 6) and depends on distance: 10 away → 0.11–0.39, 60 away → 0.24–0.55. Far outcomes start a second bump, and the readout averages the two.
- A running average needs fraction 1/c, independent of distance (1, ½, ⅓, … → 0.01). The bump does not do that without extra machinery (a gain schedule tied to age, a reset for recruitment, two-bump suppression). Each adds tuning; the drift remains.

## Alternative: memory in synapses and excitability, fast signals in spikes
Brains keep slow memory in synapses and intrinsic excitability, not only in persistent firing. Each remaining HARE number maps onto a known local mechanism:
- Running mean m: Hebbian averaging of the input spike pattern into the unit's synapses (B3's rule). Its centroid equals the running mean of the outcomes exactly, read out by the downstream population-vector decode.
- Age c / learning rate 1/c: per-synapse uncertainty that shrinks with evidence (Bayesian synapses; Aitchison et al. 2021, Synaptic Filter).
- Spread SS: second moment of the same synaptic averaging.
- Prior weight w: intrinsic excitability (Nessler et al. 2013: priors live in excitability), set from the unit's recent firing.
- Readout Σ w·m: a population-vector decode by an output population.
Implemented literally (noise-free, unbounded), this is mathematically identical to the current code. The honest version adds realistic synaptic limits: bounded weights, plasticity noise, finite resolution. Then it measures the cost on a held-out set, the same way spike counts and LIF dynamics were costed.

## Open
- E2 (no circuit reset between trials; prior weight carried in ongoing activity) is independent of this choice and still needed for "continuous".
