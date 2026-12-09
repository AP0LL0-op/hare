# R111 — Sealed test of graded HARE (GD) on two fresh datasets (pre-registered Dec 8 2026, before any fit to these data)

## Data (fresh; never used in development; sealed at download — hashes in LEDGER_fresh.json)
- **McGuire, Nassar, Gold & Kable 2014 (Neuron)**, OpenNeuro ds003772 v1.0.1. A helicopter change-point task on a 0–300 screen (linear). 32 healthy adults, each doing 4 runs × 120 trials, with noise SD 10 or 25 alternating by run.
- **Vaghi, Luyckx, Sule, Fineberg, Robbins & De Martino 2017 (Neuron)**, Cambridge repository (Vortex_ocd_fulldata.mat). The Vortex predictive-inference task on 360 circular positions: 4 blocks × 75 trials, SD 12, hazard .125. Participants: 25 healthy controls and 24 OCD patients. Same design family as Seow & Gillan 2020, but an independent lab sample.
- **Looks before this prereg:** documentation, column names and task-design constants (noise, hazard, positions, counts), plus a structure-only loader check (people, trial counts, finiteness). No model fit and no behavioral summary.
- **Group codes:** participant labels HC = group 1, OC (OCD) = group 0.

## Frozen models (code SHA-256 in FROZEN.txt; run111.py aborts if anything changed)
- **GD (R110, confirmed on 1,400 development people):** Mish with an ordinary rate a_t = a + (1 − a)·D_t. 5 knobs.
- **Mish** (R99 MiSh-L). 5 knobs.
- **Fair Bayesian RBO-S** (R104b). 6 knobs.
- Smoke-tested on development people only (the controls person reproduces the stored Mish BIC 3,390.8).

## Criteria (applied to each dataset separately; bar = 2 BIC/person)
- **T1 (fit):** GD vs Mish has summed ΔBIC ≤ −2n, and GD is better for more than half the people.
- **T2 (fit):** GD beats RBO-S by summed ΔBIC ≤ −2n.
- **T3 (behavior):** GD's own-knob group profile error is not reliably worse than Mish's: the lower bound of the bootstrap 95% CI of (GD − Mish) is ≤ 0. Simulations use common seeds, 20 reps.
- A dataset is **confirmed** if T1 and T3 pass. T2 is reported as pass/fail.
- **GD is adopted as the new HARE baseline** if both datasets are confirmed.
- Any failure is reported plainly, and nothing in the models changes in this round.

## Reported, not criteria
- Mish vs RBO-S (replication of R104/R105).
- The fit gain by surprise size (prediction: gains on moderate surprises plus some on large ones, as in R110).
- Vaghi HC and OCD analysed separately (exploratory; the models were developed on non-clinical samples).

## Procedure
1. Vincent runs `run111.py` once. It verifies the code and data hashes and refuses to run a second time.
2. Then `analyze111.py`.
3. Report T1–T3 for each dataset first, then the full report.
4. Log the opening in data-ledger.md.

Credits: data from McGuire et al. 2014 and Vaghi et al. 2017. Models credit Nassar et al. 2010 and 2021 (see R110 prereg).

## Amendment (Dec 8 2026, before the seal is opened; criteria T1–T3 and the adoption rule are unchanged)
Reported comparison models added, so the sealed result is not judged only against our own models:
- **N21:** the Nassar et al. 2021 model (R112 port, which equals the original code to 6e-15). It is added even though its R112 model-recovery check
  missed the 80% bar (76.5%). That miss means BIC sometimes credits N21-like data to GD, a bias in GD's favor, so leaving N21 out
  would flatter HARE. Reported: ΔBIC GD − N21 and the share of people; behavior N21 vs GD (bootstrap CI); raw fit difference by surprise size.
- **M1S-h** (R80), **textbook reduced Bayesian observer RBO** (R104a), **plain delta rule** (3 knobs).
- **Told-HARE T1/T2** (R113 design): GD given the true noise SD (T1), plus condition labels (T2), the same information N21 gets.
  Reported: T1/T2 − N21 and GD − T1/T2.
None of these are criteria. All fits are maximum likelihood with the same scoring as the rest of R111.
