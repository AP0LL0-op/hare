# R107 — Post-reset boost: per-person dial vs task stability (Dec 7 2026)

Pre-registered (claude/round107-prereg.md). 1,400 development people (963 + 437 Seow). Run on Vincent's PC.

## Result — neither supported (pre-registered)
| | Seow (437) vs Mish | development (963) | all 1,400 | behavior Seow / dev (vs Mish) |
|---|---|---|---|---|
| fair Bayesian (reference) | −547 | +14,754 | +14,207 | — |
| shared boost, R106 (reference) | −494 | +14 | −480 | −.30 / ±0 |
| **per-person dial (Vincent's hypothesis)** | **+954** | +2,957 | +3,910 | **−.36** [−.44, −.26] / −.08 [−.17, −.01] |
| **task-stability boost (g .5)** | +93 | −163 | −70 | −.16 / −.02 (n.s.) |
- Per-person dial: improves behavior most, but the extra dial (~5.7 BIC/person) isn't earned: better for only 19% of Seow people; 41% pick g = 0.
- Task-stability: worse than a boost in every block (Seow +93 vs −494) → the boost on Seow isn't confined to stable blocks.
- **Physiology check:** boost dial test–retest across Loosen sessions ρ .11 [−.02, .24] — weak, not reliably above 0; unrelated to the other traits (|ρ| ≤ .09).

## What it means
- The data can't support a per-person boost dial: with ~10–25 resets per person, a person's boost strength isn't pinned down well enough to pay for a
  dial or to replicate across sessions. That's a limit of these tasks, not evidence against physiology setting it.
- The best boost remains the shared small one (R106), tying the fair Bayesian model on Seow.
- The cleaner test of "boost is set by noradrenaline" is an intervention within the same people: Jepma et al. 2016 (catecholamine drug vs placebo, change-point
  task, N = 32, public on Dryad). Prediction: the boost (and/or q) shifts under the drug while θ, f, lapse stay put.

Files: PREREG.md, swap107.py, run107.py, results107.json (PC), analyze107.py, summary107.json, chart107.py/png.
