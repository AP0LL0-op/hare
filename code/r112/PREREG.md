# R112 — Build + validate the Nassar et al. 2021 model (N21) on development data, and compare it with graded HARE (pre-registered Dec 8 2026, before any full run)

## Why
N21 is the closest published model to graded HARE: a normative graded learner plus a non-update probability that depends on the size of the prescribed update. It needs to be validated before it joins the R111 sealed test. In the meantime, it gets a development-data comparison with GD (R110).

## Model (n21.py)
- **Source:** a line-by-line Python port of the authors' public code: Brain2021Code, `fitFrugFunSchiz_selectBin.m` and `getTrialVarsFromPEs_cannon.m`. The model is their "bin_2CE", with 10 parameters:
  - hazard and likelihood weight
  - uncertainty underestimation (log UD)
  - update-noise intercept and slope
  - drift scale
  - non-update maximum (pScale) and width
  - context-error rates for oddball and change-point blocks
- **Settings kept from the original:** justZero, Gaussian noise, a 5% uniform mixture, soft binarization, and the original quirk that the context-error width equals the main width.
- **Adaptations (stated, applied before any result):**
  - The outcome space and uniform mixture use the task range (300 or 360).
  - All trials are scored, with no skipping of the first 3 trials of a block, so BIC is comparable with our models.
  - Maximum likelihood without priors, as in their recovery script. L-BFGS-B, started from their published prior mean plus 4 random starts.
  - Oddball blocks get a unit base drift scaled by the fitted drift scale, because their per-trial drift array is not in our files.
  - For change-point-only people, drift scale and the oddball context error are unused, so k = 8. Otherwise k = 10.

## Validation gate
- **V1 (implementation, done before this prereg):** on 6 cases, including oddball blocks, our Python log-likelihoods equal the original MATLAB code run in Octave to within 6.2e-15. Octave needed small shims for normpdf/normrnd/nanmean/nansum (eqtest/).
- **V2 (parameter recovery, reported):** simulate each person from their fitted N21 (their simulation code, open loop), refit, and compute Spearman ρ between fitted and recovered values. The core parameters (hazard, LW, update intercept/slope, non-update max and width) are expected to reach ρ ≥ .7. A failure means N21's parameters can't be interpreted, but it doesn't affect fit comparisons.
- **V3 (model recovery):** on 200 random people (seed 112):
  - N21-simulated data must be fit better (BIC) by N21 than by GD for ≥ 80% of people;
  - GD-simulated data must be fit better by GD for ≥ 80%.
- **N21 joins the R111 sealed test if V1 and V3 pass.**

## Development comparison (reported only; development data, not a confirmation)
- Summed ΔBIC GD − N21, overall, by part (dev / Seow) and by dataset, plus the share of people better fit by GD. Also Mish − N21 and RBO-S − N21.
- Behavior: own-knob group profile error, N21 vs GD (bootstrap CI).
- Mechanism: the raw fit difference by surprise size.
- Any N21 advantage will be reported plainly. Nothing in GD changes as a result of this round.

Credits: Nassar, Waltz, Albrecht, Gold & Frank 2021 (Brain), model and code; Nassar et al. 2010 (reduced Bayesian learner).
