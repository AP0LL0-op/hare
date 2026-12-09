# R110 — Graded learning rate inside Mish/HARE (pre-registered Dec 8 2026, before any R110 result; development data only)

## Why
D109 was exploratory and used data we had already opened. It found that the fair Bayesian model (RBO-S) beats Mish on moderate surprises (0.5–3 noise units) in every dataset. It does this by raising its learning rate smoothly with surprise size. It loses heavily on large surprises (5+), where Mish's all-or-none reset fits better. People's raw moves show both patterns:
- moderate surprises: partial moves that grow with the surprise;
- large surprises: about 65% full jumps.

Mish uses one fixed rate between hold and reset. The earlier "post-change fade" (R106/R107) turned out to be a weak, indirect version of this effect.

## Prior work (credits)
- **Nassar, Wilson, Heasly & Gold 2010 (J Neurosci):** the learning rate as change-point probability plus (1 − CPP) × relative uncertainty. It is graded and rises with surprise. Variant GR is this form, with Mish's per-person rate a in place of relative uncertainty.
- **Nassar, Waltz, Albrecht, Gold & Frank 2021 (Brain):** a normative graded learner plus a non-update probability that depends on the size of the prescribed update. They used post hoc categories of non-update ≤ .1, moderate .1–.9 and total ≥ .9. Controls made frequent moderate updates that increased with uncertainty. D109's move categories follow their thresholds. Mish's hold and reset sit close to their non-update and total-update account.
- **Bruckner, Nassar, Li & Eppinger 2025 (Psychological Review):** perseveration as resource-rational satisficing. This is related to Mish's hold.
- **McGuire, Nassar, Gold & Kable 2014 (Neuron); Nassar et al. 2012 (Nat Neurosci):** surprise and belief uncertainty drive the learning rate, and pupil-linked arousal predicts it trial by trial. This is the biological reading of a graded broadcast signal.
- **Wilson, Nassar & Gold 2013 (PLoS CB):** a mixture-of-delta-rules approximation.
- **Foucault et al. 2026 (eLife reviewed preprint):** a response-probability (move or not) mechanism in a normative learner.
- **What R110 adds:** a test of whether HARE's precise all-or-none reset for large surprises can coexist with a graded rate for moderate ones inside one local learner, with no new knobs. It is scored against a matched Bayesian on about 1,400 people across labs.

## Models (all 5 per-person knobs: a, θ, f, lapse, c; same grids as R99)
- **Mish** (R99 MiSh-L, frozen). The reference, refitted as an integrity check: it must reproduce the stored fits exactly.
- **GD:** ordinary rate a_t = a + (1 − a)·D_t, where D_t = q_t·r_t is Mish's own reset probability.
- **GR:** a_t = a + (1 − a)·r_t = r_t + (1 − r_t)·a (Nassar 2010 form), where r_t is Mish's change belief.
- In both variants, the update is u = a_t·d̃, its spread is c·|u|, the hold rule is |u|/s < θ, and the all-or-none reset branch (probability D_t) is unchanged. There are no new parameters.
- **Reference:** RBO-S (R104b), using stored fits.

## Data and design (nothing sealed is used)
1,400 development people: 963 original plus 437 Seow (both halves, opened in R105).
- **Screen:** 284 people (20%), stratified by dataset × Mish-rate tercile, seed 110 (sample110.json, drawn before any R110 fit). Both variants are fitted. The variant with the lower summed BIC on the screen becomes "best".
- **Confirmation:** the other 1,116 people (80%), fitting only Mish and the chosen variant, with no re-selection. It runs only if the screen passes.
- Adoption stays provisional until a fresh, sealed dataset confirms it (candidates: Vaghi 2017 original, Jepma 2016).

## Criteria (bar 2 BIC/person; the same criteria on the screen and in confirmation)
- **S1:** the best variant beats Mish in summed BIC by ≥ 2/person.
- **S2:** on neither part (development, Seow) is it worse than Mish by > 2/person.
- **S3:** it beats RBO-S in summed BIC on both parts.
- **S4:** own-knob group behavior is not reliably worse than Mish on either part. Behavior is the set-averaged profile error over 12 cells, with Seow halves pooled. It passes if the lower bound of the bootstrap 95% CI of (variant − Mish) is ≤ 0.
- **Integrity:** the refitted Mish matches the stored fits (|ΔBIC| < 1e-6).
- **Screen pass** = S1–S4 and integrity. **Confirmed** = all of them again on the 1,116.
- If S1 and S2 pass but S3 fails: partial, reported, not adopted.

## Reported, not criteria (mechanism check)
The variant's fit gain over Mish by surprise size. Prediction: gains at 0.5–3 units, and no large loss at 5+ units.
- If the gains appear somewhere else, the D109 explanation is wrong even if the fit improves, and that will be said plainly.
- Also reported: the share of people better fit than with Mish, and the per-person ΔBIC.
