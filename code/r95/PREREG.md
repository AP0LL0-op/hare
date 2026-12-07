# R95 — Assembling the local version of M1S-h ("MiSh-L") — integration test (pre-registered Dec 7 2026, before any R95 result)

## What is assembled (each term in its grounded local form)
1. Error scale (D87): two leaky traces A ← (1−η)A + w·d², B ← (1−η)B + w; s² = A/B. Admission gate w = 1 − r_t (Student-t test, dof = B).
   **Change detector: Gaussian test against s²** (the only change from M1S-h in term 1).
2. f, θ in adapted units (R88): algebraically identical to M1S-h → unchanged.
3. Rate noise (D93): saturating, spread = .55·√(a(1−a))·|d̃| (replaces .45·a).
4. Reset (R94): all-or-none broadcast event, probability q·r (r from the Gaussian detector; q learned) → unchanged form.
Lapse = global state, unchanged. Same 4 per-person knobs; 963 development people, 8 sets; same code path as D93/R94 (Hermite integration).

## Fits
- **AS** (assembled: DW detector + saturating noise). Decomposition: **DWU** (DW detector + M1S-h noise .45·a). Reused: U (M1S-h, D91), B55 (D93).
## Criteria
- **Integration holds** if AS − U ≤ +1,926 summed BIC AND matched-shared behavior (M1S-h's 2021 medians) not reliably worse than M1S-h (bootstrap CI lower ≤ 0).
- **Additivity:** interaction = (AS − U) − [(DWU − U) + (B55 − U)]. |interaction| < 1,926 → components combine independently.
- If integration fails: attribute via DWU and B55 (which component, or the combination). Own-median behavior reported, not decisive.
