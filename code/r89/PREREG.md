# R89 — Swap 3: update variability c (pre-registered Dec 6 2026, before any R89 result)

## Equation audit
M1S-h: y ~ N(u, (c·u)² + z0²), c = .45 (borrowed; R68: not motor noise — hand spread grows only ≈ .1 per unit move).
- **Multiplicative gain noise.** If the update gain itself varies trial to trial, u = a(1 + c·ξ)·d̃ with ξ ~ N(0, 1), then given d̃ the spread is c·|u|: **identical
  to M1S-h's form**. Local reading: c = trial-to-trial coefficient of variation of the unit's gain (e.g. synaptic efficacy / release variability that scales the
  whole update). Constant CV (SD ∝ |u|) = Weber-scaled computation noise (Findling & Wyart 2019; Findling, Chopin & Koechlin 2021).
- **Spike-count (Poisson-like) noise.** If the update is carried by a count whose variance equals its mean, the spread grows as √|u| (constant Fano factor):
  variance = κ·s·|u| (s = the unit's noise scale, keeping it scale-free).
So the audit grounds the **form** of M1S-h's c as gain noise; the empirical question is which form people show, CV or Fano.

## Variants (same 4 knobs; everything else M1S-h, original code)
- **PF:** variance = κ·s·|u| + z0², κ = c² = .2025, i.e. matched to M1S-h's spread at a typical move |u| = s (no new free value).
- Sensitivity (fits only, reported, not criteria): κ = c²/2 and 2c².
Data: 8 development sets (963 people). Shared = 2021-control medians, one-step sims, 20 reps, fixed seeds. Scoring as R84.

## Criteria
- **PF better:** ΔBIC < 0 AND shared CI upper < 0 → spike-count-like noise preferred (the c form changes).
- **PF fails:** ΔBIC > +2/person (+1,926) OR shared reliably worse → constant-CV preferred; term 3's form is grounded as multiplicative gain noise (value c still
  borrowed).
- Otherwise → the data don't separate the forms.
