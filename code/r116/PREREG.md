# R116 — Sealed test on fresh independent data: graded HARE vs the Nassar 2021 model, harmonized scoring (pre-registered Dec 8 2026, before half B is opened)

## Data
- **Source:** Wall & Cooper, "Changing contexts in predictive inference" (OSF fsxh5). A helicopter task from an independent lab (University of Newcastle, not Nassar's), run on Prolific.
- **Design:** positions scaled by the authors to 0–300 (linear). 8 blocks × 50 trials: 4 change-point ("meanShift") blocks and 4 oddball ("outlier", random walk + oddballs) blocks. Outcome SD 20. About 29% of updates are exact zeros.
- **Split on arrival:** seed 20261208, by person: **half A** 51 people (exploration), **half B** 50 people (sealed; SHA-256 445a6e37… in LEDGER_wall.json, verified before parsing).
- **Looks at half B before opening:** none beyond the header row and subject column used for the split.

## Half-A pipeline check (done in the cloud before freezing; exploration half; disclosed here)
- **Loader:** 51 people, 384 usable trials each, exact-zero share .295, oddball share .50.
- **Fits** (all models, harmonized scoring):
  - GD − N21 **−3,302** (GD better 46/51)
  - GD − Mish **+141** (GD better 17/51)
  - GD − RBO-S −341
  - T1 − N21 −3,453
  - behavior GD 3.82 vs Mish 2.79 (CI −0.27..+1.74) vs N21 3.71
- **No model, constant or criterion was changed after this check.** On this task, the graded rate didn't beat Mish on half A. That is recorded here and will be reported plainly whatever half B shows.

## Frozen models and scoring
- **Models:** GD (graded HARE, R110), Mish (R99), M1S-h (R80), RBO-S (R104b), RBO (R104a), delta rule, told-HARE T1 (R113), Nassar 2021 N21 (R112 port, equal to the original code to 6e-15).
- **Scoring:** harmonized (R115). Exact-zero moves are scored as discrete outcomes in every model.
- **Code:** hashed in FROZEN.txt (29 files). run116.py verifies the hashes and refuses a second opening.
- **Data constants:** development convention for 0–300 linear screens: U = 1/300, z0 = 1.5 (now only the update-noise floor).

## Criteria (half B, n = 50; bar = 2 BIC/person = 100)
- **H1 (headline):** GD beats N21: summed ΔBIC ≤ −100, and GD is better for more than 25 of 50 people.
- **H2:** GD beats Mish: ≤ −100 and the majority of people.
- **H3:** GD beats RBO-S: ≤ −100.
- **H4:** GD's own-knob group behavior is not reliably worse than Mish's (bootstrap 95% CI lower bound ≤ 0).
- **Verdicts:**
  - Headline "GD beats N21 on fresh independent data" if H1.
  - "Graded rate confirmed on this dataset" if H2 and H4.
  - Failures are reported plainly.

## Reported, not criteria
- GD vs M1S-h, RBO and the delta rule; T1 − N21.
- Behavior GD vs N21 (CI).
- Raw fit GD − N21 by context (change-point vs oddball blocks) and by surprise size.

## Why this dataset matters
- It's an independent lab using the task design N21 was built for, including oddball blocks, where N21 is told the condition and HARE must learn it.
- R115 found N21's remaining wins were on Nassar-lab data. This is the test of whether HARE's advantage holds off Nassar's home field.
