# R114 — Probabilistic hold in graded HARE (pre-registered Dec 8 2026, before any R114 result; development data only)

## Why
- R112/R113: the Nassar 2021 model (N21) beats graded HARE (GD) on development data mostly at small errors, i.e. in the decision whether to move at all.
- GD holds with a hard threshold (hold if |u|/s < θ), blurred only by perception noise.
- N21 makes holding probabilistic: a scaled normal over the planned update, with a ceiling below 1.
- An earlier logistic soft hold (β) was removed in R80 because perception noise made it redundant. That test had no ceiling, so it didn't test whether people sometimes make tiny moves instead of holding. The ceiling is the new element here.

## Models (all built on frozen GD, R110; everything except the hold rule unchanged)
- **PA:** P(hold) = h·exp(−½(|u|/s ÷ θ)²). Gaussian falloff in HARE's noise-scaled units, with a ceiling h. 6 knobs.
- **PB:** P(hold) = h·1[|u|/s < θ]. Hard step with a ceiling h. 6 knobs. With h = 1 it is exactly GD (checked: identical likelihoods).
- **PC:** P(hold) = exp(−½(|u|/s ÷ θ)²). Gaussian falloff, no ceiling. 5 knobs (a parameter-free swap).
- **Grids:** h ∈ {.5, .6, .7, .8, .9, .95, 1}. All other grids as R99/R110. θ = 0 means no holding.
- **Locality:** every variant uses only the planned update and HARE's own learned noise scale, so it stays local and self-taught.
- **Credit:** the ceiling-plus-falloff shape follows Nassar et al. 2021's non-update function.

## Design
- **Screen:** 284 people (20%), stratified by dataset × GD-rate tercile, seed 114 (sample114.json, drawn before any R114 fit). All three variants are fitted. The lowest summed BIC is "best".
- **Confirmation:** the other 1,116, fitting only the best variant (no re-selection). It runs only if the screen passes.
- **References:** GD (stored R110 fits) and N21 (stored R112 fits).

## Criteria (bar 2 BIC/person; identical on the screen and in confirmation)
- **S1:** the best variant beats GD in summed BIC by ≥ 2/person.
- **S2:** on neither part (development, Seow) is it worse than GD by > 2/person.
- **S3:** own-knob group behavior is not reliably worse than GD on either part (bootstrap 95% CI lower bound ≤ 0).
- **Screen pass** = S1–S3. **Confirmed** = S1–S3 on the 1,116. Adoption stays provisional until a fresh sealed test.

## Reported, not criteria
- ΔBIC vs N21, overall, by part and by dataset.
- Fit by surprise size vs GD and vs N21. Prediction: gains concentrated at small surprises (0–1 noise units), shrinking N21's lead there.
- The distribution of fitted h. Prediction, if the idea is right: many people below 1.
- If the gains don't land on small surprises, that will be said plainly.
