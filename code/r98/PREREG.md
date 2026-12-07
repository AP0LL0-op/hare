# R98 — Rate-noise shape test (pre-registered Dec 7 2026, before any R98 result)

## Why
D96: the non-proportional laws cost own-knob group behavior (+.23 to +.33). D97 (descriptive): slow learners want proportional noise (σ ≈ .20 at a = .45),
fast learners want less than proportional (saturation helps at a ≥ .8); per-person free-c σ rises to ~.27 by a = .6 then flattens (D90).
After R94 the reset bypasses the rate step, so no law needs a jump exception; laws are compared on data only.

## Models (M1S-h base, reset branch unchanged, 4 per-person knobs unless stated; 963 development people)
- **U (M1S-h):** σ = .45·a.
- **Q1 (proportional on a saturating signal):** σ = c·a·√(1−a), c ∈ {.6, .7, .8} (c = .71 matches .27 at a = .6). Best c on the grid = Q1.
- **Q2 (capped proportional):** σ = min(.45·a, cap), cap ∈ {.22, .25, .28}. Best cap = Q2.
- **Q3 (noise as a trait):** σ = c_i·a with per-person c_i ∈ {.15 … 1.0} (5 knobs; D90 fits reused; BIC includes the 5th parameter).

## Criteria
- **Behavior gate (new standard, D96):** own-knob population behavior not reliably worse than M1S-h (bootstrap CI lower ≤ 0). Matched-shared behavior
  reported for Q1/Q2 (not for Q3: its shared c = .45 is M1S-h).
- **Adopt** the candidate with the best summed BIC among those passing the behavior gate, if it beats M1S-h by ≥ 1,926. Otherwise M1S-h's proportional law stays.
- If Q3 is the one adopted, the result is reported as "rate noise is a per-person trait" (the constant question becomes a trait-distribution question).
Also reported: by-set ΔBIC; D97's rate split (wrong-way / partial / full by fitted a) for the adopted model vs M1S-h.
