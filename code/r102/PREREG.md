# R102 — Grounding η (trace fade rate) in MiSh-L (pre-registered Dec 7 2026, before any R102 result)

η = .015 (borrowed) sets how fast the error-scale traces (A, B) and q's payoff counter forget: memory ≈ 1/η ≈ 67 trials. Base: MiSh-L as in R99 (5 knobs).
One η is used for both traces and q's counter (as in M1S-h).

## Models (963 development people)
- **G (shared constant re-checked):** η ∈ {.005, .01, .015, .03, .06} for everyone; best value by summed BIC (.015 = R99 MiSh-L).
- **ET (task-derived, no free parameter):** η_task = (number of noise-level changes + 1) / trials in that person's session — how often the thing being
  tracked actually changes. Median ≈ .002–.006 in Nassar/Loosen/Bruckner sets (noise fixed per session), ≈ .056 in Foucault 1 (noise changes ~80×).
- **EP (per-person trait):** η_i from the same grid; 6 knobs.

## Criteria (bar 1,926; behavior = own-knob group error vs R99 MiSh-L, common seeds; pass = bootstrap CI lower ≤ 0)
1. **Grounded by the task:** ET within +1,926 of MiSh-L (or better) AND behavior passes, AND EP does not beat ET by ≥ 1,926.
2. **η is a trait:** EP beats both MiSh-L and ET by ≥ 1,926 AND behavior passes → 6th trait.
3. **Stays a constant:** neither → η remains a fitted constant (best G value reported; .015 kept unless another grid value beats it by ≥ 1,926).
Also reported: EP's η by set (does Foucault prefer faster forgetting?), ρ(η_i, η_task).
