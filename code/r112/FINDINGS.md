# R112 — Nassar et al. 2021 model (N21): validation + development comparison (Dec 8 2026)

Pre-registered (PREREG.md). 1,400 development people. Old (pre-R115) scoring; superseded by R115 for model comparisons.

## Validation
- **V1 (port = original code):** passed. Max log-likelihood difference 6.2e-15 against the authors' MATLAB run in Octave (eqtest/).
- **V2 (parameter recovery):** passed on the core parameters (hazard .94, LW .78, update intercept .96, slope .89, non-update max .91, width .74).
- **V3 (model recovery, 200 people):** failed narrowly. N21-simulated data were won by N21 for 76.5% of people (bar 80%); GD-simulated data by GD for 91%. The failure direction biases comparisons toward GD, not N21. N21 was added to later sealed tests as a reported comparison only.

## Development comparison (old scoring)
- GD − N21 = +14,096 overall (N21 better), driven by the Nassar-lab and Bruckner tasks; GD better on Seow (−5,726), Foucault exp 1 and Loosen.
- N21 is told the true noise SD and the condition labels; HARE learns them. R113 measures that gap; R115 re-scores everything with identical treatment of exact-zero moves.

Credits: Nassar, Waltz, Albrecht, Gold & Frank 2021 (Brain), model and code.
