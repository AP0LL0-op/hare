# D86 — Do people tolerate big errors more while their noise estimate rests on little evidence? (pre-registered Dec 6 2026, before computing)

## Why
R84: M1S-h's Student-t surprise test (tails set by the evidence count B) beats a Gaussian test by ~6k BIC, whatever the scale estimator. The specific claim
"tolerance for big errors narrows as evidence about the noise scale accumulates" has no direct test in the literature we found (research-r85). This checks the
behavioral signature directly.

## Where the two models differ
In M1S-h, B is small only at the **start of a session** (the noise layer carries over across blocks and forgets slowly, B → ~1/η ≈ 67). Early on, the t test has
heavy tails, so a big error is less often read as a change → fewer full jumps. The Gaussian-test variant (NT: same estimator, Gaussian test) lacks this.
After a noise switch B stays large, so the models barely differ there (secondary, descriptive only).

## Data and measure
8 development sets (963 people; Foucault exp 2 not used). CP context only. Big errors: z = |d|/σ ≥ 2. Full move: y ≠ 0 and y/d > .8.
Early = the first 30 scored trials of the session; late = the rest. Bins z ∈ [2, 4), [4, ∞); per set, pooled rates per bin, Δ = mean over bins of
P(full | early) − P(full | late) (bins need ≥ 20 early trials pooled in the set).
Same Δ from one-step sims (20 reps, fixed seeds) of **M1S-h** (own R84 fits) and **NT** (own fits, refit this round with knobs saved).
Key quantity per set: G = |Δ_people − Δ_NT| − |Δ_people − Δ_M1S-h| (positive = M1S-h closer). Summary: mean G over sets with valid bins, bootstrap 95% CI over people.

## Pre-declared reading
- Mean G CI wholly above 0 AND Δ_people < 0 (fewer early full jumps) → **supports evidence-weighted tolerance**.
- Mean G CI wholly below 0 → **NT's Gaussian test matches the early/late pattern better**; the t test's fit gain comes from elsewhere.
- Otherwise → inconclusive.
Caveat stated in advance: early trials also mix task learning (people are still learning change points/instructions), so Δ_people alone is not diagnostic;
only the comparison with the two models is.

## Secondary (descriptive)
Same measure in the 10 trials after each within-session noise switch vs the rest (B1, Foucault exp 1).
