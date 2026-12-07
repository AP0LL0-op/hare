# R99 — Re-assemble MiSh-L with trait rate noise — integration test (pre-registered Dec 7 2026, before any R99 result)

## Assembled model (AS2)
Gaussian change detector + evidence-weighted admission gate on the scale trace (D87 "DW"), proportional rate noise with a **per-person level c_i**
(σ = c_i·a, c_i ∈ {.15, .25, .35, .45, .6, .8, 1.0}; R98), reset = all-or-none event w.p. q·r (R94), f/θ in adapted units (R88), lapse. 5 per-person knobs.
963 development people. Run on Vincent's PC (all cores); analysis in the cloud.

## Comparisons (summed BIC; bar ±1,926)
- vs M1S-h (U, D91 fits): **integration holds** if AS2 − U ≤ +1,926 AND own-knob behavior not reliably worse than M1S-h (bootstrap CI lower ≤ 0;
  common seeds with D96).
- vs FC (M1S-h detector + per-person c, D90): detector swap still holds with trait noise if AS2 − FC ≤ +1,926.
- Additivity: interaction = (AS2 − U) − [(DW − U = −151) + (FC − U = −9,191)]; |interaction| < 1,926 → independent.
