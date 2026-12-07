# D91 — Is the update noise scaled to the error (ζ) or to the update (c)? (pre-registered Dec 7 2026, before any D91 result)

## Why
D90 (here) and R90 (other chat, independent rebuild) both found per-person best c falls as the rate a rises, and c·a ≈ .245 is far more constant than c across
people (IQR/median .57 vs 1.0) and datasets (.20–.28 vs .35–.60), matching Findling & Wyart's human ζ (.25). If update noise SD = ζ·|perceived error|, then
measured relative to the update it is ζ/a, which produces the c–a link automatically.

## Models (same 4 per-person knobs a, θ, f, lapse; everything else = original M1S-h; one shared group constant each)
- **U (M1S-h):** ordinary move y ~ N(u, (c·u)² + z0²), u = a·d̃, c = .45 (group optimum on the R90 grid: .30 +3,541, .45 0, .60 +8,799).
- **E:** y ~ N(u, (ζ·|d̃|)² + z0²), d̃ = d + f·s·ε (the perceived error the unit already has). ζ ∈ {.20, .25, .30, .35}; the best ζ on this grid is the
  E model (one group constant, chosen the same way c was). ζ = .25 also reported as the external (Findling) value.
Data: 8 development sets (963 people). Foucault exp 2 not used.

## Criteria
- **Error-scaled:** best-ζ E vs U summed ΔBIC ≤ −1,926 (2 per person) AND shared behavior not reliably worse (bootstrap CI lower bound ≤ 0).
- **Update-scaled:** ΔBIC ≥ +1,926.
- Otherwise **not separated** (both forms fit about equally; then prefer the one with fewer borrowed values only if it also passes behavior).
Reported: ΔBIC by set, share better, shared and population behavior (one-step, 20 reps, seeds as R84), ρ(fitted a, implied c) under each model,
and whether the c–a link from D90 disappears under E (refit free ζ per person is out of scope).

## What it decides
Error-scaled → the noise constant is ζ ≈ .2–.3 relative to the perceived error, c disappears into ζ/a, and ζ becomes the target for the circuit-level
derivation (does a unit's intrinsic noise produce ζ ≈ .25 with typical biological settings?). Update-scaled → keep c; the c–a link needs another explanation.
