# R84 — Swap 1: local spread rule for the error scale (written before any full R84 result, Dec 6 2026)

## Why
First swap of the hardware-rewrite phase (research R83). M1S-h tracks its error scale with a Bayesian Student-t estimate with forgetting (M1N noise layer).
Question: can a local rule a neuron could run replace it without losing fit or behavior? Local candidate: Möller, Manohar & Bogacz 2022 (PLoS Comput Biol):
δ = (r − m)/s, s += α_s(δ² − 1), stochastic fixed point at the true SD; implemented as dopamine-gated corticostriatal plasticity.

## Setup
- **Code rebuilt.** The R72–R81 code was not available (not in the PC archive). M1S-h was rebuilt from the findings docs on top of the verified M1N code
  (r62/noiseN.py reproduces R62 BICs exactly): circular sets scored with wrapped residuals (R72); perception noise d̃ = d + f·s·ε, u = a·d̃, hard hold if
  |u|/s < θ, ordinary move ~ N(u, (c·u)² + z0²) (R73, R80); jump branch y ~ N(d, √((f·s)² + z0²)); lapse. 81-point grid for the perception-noise integral,
  hold mass computed analytically. Four per-person knobs (a, θ, f, lapse) on the existing grids. c .45, η .015.
- **Baseline check (reported, not a criterion):** rebuilt M1S-h shared/population behavior and ΔBIC vs M1N compared with published R73/R80 numbers.
  If the rebuild is far off (shared behavior differs by > 0.5 from 6.60), that is stated, and Swap 1 is still read against the rebuilt baseline (same code).
- **Data:** 8 development sets (Nassar 2021 controls, Nassar 2019, Loosen s1/s2, Bruckner 1–3, Foucault exp 1; 963 people).
  **Foucault exp 2 is not used:** half-A IDs live in r76/LEDGER.json, which is unavailable, and reconstructing the split risks opening half B.
  The exp 2 folder was deleted from the local clone. (R80 used 978 people incl. exp 2 half A.)

## Variants (only the noise layer changes; same 4 knobs, no new values)
- **L1:** log s ← log s + k_t·w_t·(δ² − 1)/2, δ = d/s, k_t = max(1/(n_eff + 1), η), w_t = 1 − r_t (as M1N weights). Starts from the first error. Gaussian surprise test
  with variance s². Log-domain form chosen so the rule is scale-free across tasks (the additive form needs a task-specific α_s); same fixed point.
- **L0:** as L1 with a fixed step k = η (strictly local, no trial count).
- Error scale used everywhere downstream: s_hold = s·√((2 − a)/2), as in M1S-h.
- Note: L1 is close to the old M1 noise layer (Gaussian, count-based step) minus the range start; R62 found the Bayesian Student-t layer better (−983).

## Criteria (original R51 scoring; per-person fits; shared knobs = 2021-control medians under each model; one-step sims, 20 reps, fixed seeds)
- **G (grounded):** summed ΔBIC vs M1S-h ≤ +2 per person (≤ +1,926 total) AND shared behavior (mean of 7 sets) not reliably worse:
  bootstrap 95% CI of (variant − M1S-h) has lower bound ≤ 0.
- **Better:** summed ΔBIC < 0 AND shared CI upper bound < 0 → adopt the variant as the new baseline.
- **Fail:** neither. Reading: the Gaussian count-free local rule is not equivalent; try another candidate (e.g. a heavy-tailed local rule) before concluding the term is wrong.
- Reported: ΔBIC by set (Foucault exp 1 included in totals), share of people better, population-knob behavior, Foucault exp 1 shared behavior,
  per-set median ratio s/σ (early and whole session).

## Peeks (disclosed)
- Smoke check before writing this PREREG: N, L1, L0 fit on the first person of 2021 controls, Loosen s1 and Foucault exp 1 (BICs seen for those 3 people only:
  controls N 3381.6 / L1 3383.6 / L0 3371.9; pt1 990.3 / 988.3 / 990.4; fou1 9515.0 / 9802.0 / 9792.1).
- No other R84 output seen.

## Amendment (Dec 6 2026, before looking at any R84 output)
The original R72–R81 code arrived mid-round (Project doc `claude/code/m1sh-core.md`). The rebuilt-code run had finished but **its outputs were not opened**.
- **Primary analysis now uses the original M1S-h code** (`r80/pass80.py`, B0 path verbatim; 64-node quadrature; jump branch N(d, f·s)). Swap 1 variants
  L1/L0 replace only `N.learn` (the noise layer) and feed the same `pass80.lik(..., hard=True)` and `pass80.sim`. Files: `swap84.py`, `run84b.py`, `analyze84b.py`.
- Criteria, variants, data (963 people, no exp 2) and scoring unchanged.
- The rebuilt-code run (`m1sh.py`, fits84.json/sims84.json) is reported afterwards as a robustness check only.
