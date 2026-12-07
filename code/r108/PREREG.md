# R108 — Dial-reduction screen, in small batches (pre-registered Dec 7 2026, before any R108 result; development data only)

Goal (Vincent): find dials that don't earn their place. Method: make one per-person dial into one shared group value at a time; the data decides.
**Screen:** 141 of 1,400 development people (10%), drawn within each dataset by sorting on Mish's fitted learning rate and taking every 10th person from a
seeded offset (seed 10800; screen108.json). **Check:** any screen candidate must hold on the other 90% (1,259) before it counts.

## Batch 1 (this run): shared perception noise f, shared lapse, shared update noise c — one at a time
Base: Mish (R99 MiSh-L, 5 knobs). Variant: that dial fixed at one group value (best grid value by summed BIC on the screen); 4 knobs.
Note: per-person c already beat shared c by ~9k on the full development data (R98); included because it is free to compute here.

## Screen criteria (per variant; bar 2 BIC/person = 282)
- **Share it:** shared version not worse than Mish in summed BIC (ΔBIC ≤ 0) AND own-knob behavior not reliably worse → go to the 90% check.
- **Borderline:** 0 < ΔBIC ≤ +282 → candidate for a shrinkage (partial-pooling) version in a later batch.
- **Keep per-person:** ΔBIC > +282.
On the 90% check the same rule applies with bar 2/person (2,518).

## Batch 2 (added before running it): quick shrinkage check, held-out scoring, all models treated the same
Screen (141). Each person's trials split into alternating 10-trial chunks (2 folds). For each model (Mish, M1S-h, fair Bayesian RBO-S), knobs are fit on
one fold and scored on the other (sum of held-out log-likelihood, both directions).
- **No pooling:** best knobs on the training fold (current practice).
- **Shrinkage:** MAP knobs = training log-likelihood + log prior, prior = product of each knob's population distribution (leave-one-out over the other
  screen people's no-pooling training fits, +1 smoothing); strength fixed at 1 (plain Bayes), not tuned.
Reported (bootstrap CI over people): (1) does shrinkage raise held-out fit for each model; (2) held-out ranking Mish vs RBO-S vs M1S-h with and without
shrinkage. Screen only; a positive result would need the 90% check.

## Batch 3 (added before running it): shared learning rate a, shared hold threshold θ — same rules as batch 1, same screen (141). Run on Vincent's PC.
