# R100 — Do MiSh-L's traits co-vary the way the neurochemistry predicts? (pre-registered Dec 7 2026, before any R100 result)

Source of predictions: research-r100-neurochemistry.md. Traits: R99 MiSh-L per-person fits (a, θ, f, lapse π, c) + q = mean learned jump trust
(after the first quarter of trials) under each person's fitted a. 963 development people.

## Control for fitting trade-offs (recovery null)
For each person, simulate data from knobs **shuffled independently across people within the same set** (keeps each trait's distribution, removes true
correlations), on their own trial sequence; refit with the same MiSh-L fit. 2 replicates (seeds 10001, 10002). Correlations in refits = what fitting alone produces.
Statistic: Spearman ρ. Effect = observed ρ − mean null ρ; 95% CI by bootstrap over people (observed) combined with the null's spread.

## Predictions
- **P1** (c and lapse both tonic-NE): ρ(c, π) > 0.
- **P2** (tonic NE suppresses phasic resets): ρ(c, q) < 0 and ρ(π, q) < 0.
- **P3** (one catecholamine gain sets rate and its noise): ρ(a, c) > 0. (D90 saw −.44 raw; prediction stated anyway.)
- **P4** (θ dopaminergic, separate from NE): ρ(θ, c) and ρ(θ, π) ≈ 0 (effect CI includes 0 and |effect| < .10).
- **P5** (stability; Loosen sessions 1→2, 219 people): test–retest ρ of c and π ≥ that of a (reported with CIs; descriptive comparison).
Verdict per prediction: supported (CI excludes 0 in the predicted direction / P4 as stated), opposite (CI excludes 0 the other way), or no evidence.
