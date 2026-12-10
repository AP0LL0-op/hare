# D134: HARE v2 vs SIAS-style hard surprise gates (exploratory, Dec 9 2026)

Exploratory analysis run after HARE v2 was fixed. Not preregistered. Split C of Foucault & Meyniel 2024 was not used.

**Why.** He, Scott, Frank, Calderon & Nassar (bioRxiv 10.1101/2025.03.13.643078, v3 Jul 2026), "SIAS", is the closest prior work. It is a circuit model with local Hebbian learning plus a thalamocortical reset when surprise crosses a threshold, with one threshold per person, fitted to McGuire 2014 (32 people) by MSE on average learning rates around change points. Their code is not public, so this tests their **gating rule inside HARE**, not their circuit.

**Data.** 1,762 opened sessions: the R126 set of 1,685 plus Foucault & Meyniel 2024 splits A and B.

**Files.** `sg134.py`, `run134.py`, `analyze134.py` (D134); `sgs134.py`, `run134b.py`, `analyze134b.py` (D134b); `sgq134.py`, `run134c.py`, `analyze134c.py` (D134c). Per-session results are in `results/results134*.json`. Per-session rows for withheld datasets are removed, as in other rounds. Participant IDs are pseudonymized and match `results133_*.json`.

## Models (6 knobs each; ln n charged for the 6th, as in R133)
HARE's change signal D = q·r is replaced by a 0/1 gate g. The gate drives the reset branch, the graded rate (a + (1−a)g) and the noise-learner weight (1 − g). Everything else is unchanged. The gates have no commit share, because SIAS has none.
- **SGF:** |d| > T·range. A fixed raw threshold with no knowledge of the noise; this is SIAS's fitted model.
- **SGA:** |d| > α·S̄, where S̄ is the EMA (τ = 5) of |d| since the last reset (SIAS eq. 5).
- **SGN:** |d|/√S > κ, using HARE's learned noise. This bridges hard and graded switching.

## Results (ΔBIC = gate − HARE v2; positive = HARE better)
| | SGF | SGA | SGN |
|---|---|---|---|
| sessions HARE better | 1,437/1,762 (82%) | 1,683 (96%) | 1,478 (84%) |
| median per session | +30 | +61 | +27 |
| McGuire (SIAS's data), HARE better | 28/32 | 31/32 | 31/32 |

- HARE wins the sum in all 20 dataset splits, for all three gates.
- Choosing the best gate per session post hoc, with no penalty, HARE is still better for 1,309/1,762 sessions.
- SGN sometimes collapses. Excluding flagged changes from noise learning shrinks the noise estimate, so the gate keeps firing. Because of this, report counts and medians, not sums.

## D134b: noisy adaptive gate
g = Φ((|d| − αS̄)/(wS̄)), w ∈ {.25, .5, 1, 2, 4}; 7 knobs (2 ln n).
- HARE beats the noisy gate for 1,606/1,762 sessions (91%); median +33; all 20 splits positive.
- Most sessions chose w = 2 or 4 (1,169/1,762), the most graded end of the grid.

## D134c: gates plus HARE's commit share (386-session D130 screen set)
D = q·g, which isolates graded vs hard switching.
| | HARE better | median ΔBIC |
|---|---|---|
| SGA (adaptive, no q) | 363/386 (94%) | +62.5 |
| SGAq (adaptive + q) | 347 (90%) | +27.5 |
| SGN (learned noise, no q) | 321 (83%) | +23.1 |
| SGNq (learned noise + q) | 274 (71%) | +7.1 |

**Reading.** Most of HARE's edge over SIAS's rule comes from two things: (1) judging surprise against a learned noise estimate that excludes probable changes, and (2) the commit share, which learns whether past switches paid off. Graded rather than hard switching adds only a small but consistent advantage (about +7 BIC per session).
