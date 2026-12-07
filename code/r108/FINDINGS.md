# R108 — Dial-reduction screen, in small batches (Dec 7 2026)

Pre-registered (PREREG.md). Screen = 141 of 1,400 development people (10%, stratified by learning rate within each dataset; screen108.json).
Any "share it" candidate must hold on the other 90% before it counts. Bar on the screen: 2 BIC/person = 282.

## Batch 1 — shared f, shared lapse, shared c (one at a time)
| dial made shared | best shared value | ΔBIC vs Mish | per person | people fine with shared | behavior vs Mish | verdict |
|---|---|---|---|---|---|---|
| perception noise f | .5 | +2,624 | +18.6 | 49% | +.31 [+.07, +.64] | keep per-person |
| lapse | .05 | +422 | +3.0 | 62% | +.11 [−.09, +.50] | keep per-person (just over the bar) |
| update noise c | .45 | +1,027 | +7.3 | 55% | +.08 [−.22, +.42] | keep per-person |
- No dial can be shared. f clearly needs to be per person; lapse is closest (most people fine with one value, a minority needs its own).
- Pattern in all three: roughly half the people are fine with the group value and half aren't → the shrinkage (partial pooling) pattern.

Files: PREREG.md, screen108.json, run108.py, analyze108.py, results108_b1.json, summary108_b1.json.

## Batch 2 — quick shrinkage check (held-out scoring, same treatment for all models; screen 141)
Held-out log-likelihood (alternating 10-trial chunks, 2 folds; + = first model better). Units are log-likelihood (×2 ≈ BIC units).
| comparison | no pooling | with shrinkage |
|---|---|---|
| shrinkage gain, Mish | — | +47 [−112, +202] |
| shrinkage gain, M1S-h | — | −7 [−91, +87] |
| shrinkage gain, fair Bayesian | — | −65 [−236, +120] |
| Mish vs fair Bayesian | **+846 [+8, +1,746]** (57% of people) | **+958 [+134, +1,887]** (55%) |
| Mish vs M1S-h | +180 [−152, +525] (53%) | +234 [−109, +572] (54%) |
- Shrinkage doesn't change held-out fit for any model → per-person dials are not overfitting enough for pooling to matter here. Not the lever.
- With penalty-free held-out scoring, Mish beats the fair Bayesian model on the screen (CI excludes 0 both ways); its edge over M1S-h is positive but not
  reliable at this sample size.
Files: shrink108.py, shrink108_tables.npz, ana_shrink108.py, summary108_shrink.json.

## Batch 3 — shared learning rate a, shared hold threshold θ (screen 141; Vincent's PC)
| dial made shared | best shared value | ΔBIC vs Mish | per person | people fine with shared | behavior vs Mish | verdict |
|---|---|---|---|---|---|---|
| learning rate a | .6 | +3,224 | +22.9 | 40% | +1.01 [+.60, +1.85] | keep per-person |
| hold threshold θ | .25 | +2,694 | +19.1 | 43% | +.90 [+.49, +1.38] | keep per-person |

## Conclusion of the screen
All five dials earn their place (costs of sharing, per person: a 22.9, θ 19.1, f 18.6, c 7.3, lapse 3.0), and shrinkage doesn't change held-out fit.
Mish's 5 per-person traits are justified; the weakest is lapse. No 90% check needed (no candidate passed the screen).
