# R133 — Sealed test of HARE-6 (GD + jumpiness k) on fresh data (pre-registered Dec 9 2026, before split B is opened)

## Why
- D130: a per-person surprise sensitivity k (jumpiness) beat GD on the 386-person screen (13/13 sets).
- It held out on 1,116 development people: −8,224 BIC, about −7.4/person, 10/10 sets. Copiers account for only 4–17% of the gain.
- Retest ρ = .27, so k behaves like a state, not a trait. D131/D132 found no clean merge with another knob.
- Vincent chose HARE-6 as the v2 candidate (Dec 8). This round tests it once, on fresh sealed data from a different lab.

## Data
- **Source:** Foucault & Meyniel 2024, "Two determinants of dynamic adaptive learning for magnitudes and probabilities" (Open Mind; Zenodo 11180859, ada-learn v1.0). Magnitude task only.
- **Task:** the participant estimates a hidden thrower's position from where snowballs land.
  - Linear screen; noise SD 10/300; change probability .1, minimum run 3.
  - 75 outcomes per session; 6 sessions in the main study, 10 in the pilot.
- **3-way split on arrival (Dec 9):** seed 20261209, one person = all their files, stratified by study.
  - Split B has **38 people with magnitude data** (43 people in all). It's sealed: zip and per-file SHA-256 are in LEDGER_fm24.json and verified before parsing.
  - Split C (37 with magnitude data) stays sealed for the next major version.
- **Looks at B before opening:** file names only. Split attempt 1 matched no subject, so all data was sealed unopened (logged).
- **Information parity:** claude/round133-parity-manifest.md. Every model is noise-blind and none gets the change rate. People had between-session feedback that no model gets (logged limitation).
- **Fixed data rules:**
  - magnitude data in two studies → main study only;
  - two runs of the same study → earliest run only (one person in A did the main study twice).

## Frozen models (claude/round133-freeze.md)
- **Candidate HARE-6:**
  - learner: D130 `learn_k`, verbatim;
  - k per person from {.25, .33, .45, .6, .8, 1 (= GD), 1.3, 1.7};
  - BIC = best fit + ln n, charged even when k = 1 wins.
- **Comparison base:** GD (harm115.fit_gd).
- **Reported only:**
  - HARE-6 + settling counter SU (c = .5, not refit);
  - N21 noise-blind and RBO-S noise-blind (R126, verbatim);
  - frozen v1 Mish.
- **Scoring:** harmonized discrete-zero (R115).
- **Simulation:** own knobs, 20 reps, common random numbers for GD and HARE-6.
- **Code:** FROZEN133.txt (the r133 code, the fm24 loader and ledger, and the full import chain). run133.py verifies the hashes, refuses a second opening of B, and refuses C.

## Split-A pipeline check (open split; disclosed)
analyze133.py, with the criteria below, was written before the full split-A results came in. A 2-person smoke test was seen first (pipeline only). Nothing in the models, criteria or code is changed because of the split-A results. Results:
- **Reproduction:** the PC reproduced the cloud split-A fits exactly (max BIC difference 0 for HARE/RBO-S; N21 within 0.88, from its optimizer).
- **P1 would PASS, narrowly:** HARE-6 − GD = −1,753 (bar −78), but only **21/39 people better**, and the Wilcoxon **p = .046** sits just under .05.
- **The gain is concentrated:** the 5 copiers give −1,295; the other 34 people give −459.
  - Best k: 15 people at k = 1 (GD), 13 jumpier, 11 more stubborn.
  - By study: pilot −557, pos→prob −766, prob→pos −431.
- **P2 would PASS:** profile error GD 2.25 vs HARE-6 2.23 (CI −.66..+.48).
- **Behavior (reported):**
  - full-jump share: observed .131; GD simulates .091, HARE-6 .102 (closer, CI −.024..+.001);
  - zero share: matched by both (.25).
- **Reported comparisons:**
  - HARE-6 − N21-blind −294 (25/39); GD − N21-blind +1,460;
  - HARE-6 − RBO-S-blind −2,877; HARE-6 − Mish −1,637;
  - HARE-6 + SU − HARE-6 −409 (SU helps here; reported only).
- **Expectation stated before opening B:** the sum criterion is likely to pass, but the Wilcoxon clause is fragile. On A it passed by a hair, and most of the gain comes from a few copiers. With n = 38, a fail of the Wilcoxon clause on B is a real possibility. It will be reported plainly either way.

## Criteria (split B, n = 38; bar = 2 BIC/person = −76)
- **P1 (fit):** Σ(BIC_HARE-6 − BIC_GD) ≤ −2n AND one-sided Wilcoxon signed-rank on the per-person differences, p < .05.
  - Power (dev bootstrap, n ≈ 39): .99 at the full dev effect, .92 at half (sum); .83 (Wilcoxon).
- **P2 (no collateral damage):** the simulated 12-cell learning-rate profile error is not reliably worse for HARE-6 (bootstrap 95% CI lower bound of err_H6 − err_GD ≤ 0).
- **Verdict:** HARE-6 is confirmed and k is adopted into HARE if P1 and P2 pass. Otherwise "not confirmed by the pre-registered rule", reported plainly with what passed.

## Reported, not criteria
- Full-jump share and zero share, observed vs simulated (GD vs HARE-6), with bootstrap CIs.
- HARE-6 and GD vs noise-blind N21, noise-blind RBO-S and Mish (summed ΔBIC, people better).
- HARE-6 + SU vs HARE-6.
- By study (main vs pilot); copiers vs others (fixed rule: copy share > .4); the distribution of best k.

## Prior work (credits)
- Data and task: Foucault & Meyniel 2024.
- Likelihood-weight analogue of k: Nassar, Waltz, Albrecht, Gold & Frank 2021.
- Change-point learner: Nassar et al. 2010.
- Full list in d130/d131 findings.

## Procedure
1. The cloud runs split A → results133_A_cloud.json.
2. Vincent runs `run133.py A 16` on the PC → `check133.py` (must print OK).
3. `freeze133.py` writes FROZEN133.txt.
4. `run133.py B 16` once → `analyze133.py B`.
5. Report P1/P2 first, then the full report. Log the opening in data-ledger.md.
