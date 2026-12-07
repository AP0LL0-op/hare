# R103 — Form of q ("trust the alarm") in MiSh-L (pre-registered Dec 7 2026, before any R103 result)

q multiplies the change belief r to give the jump probability q·r. In MiSh-L (R99) q is **learned**: a fading tally (η .015) of whether past full jumps
would have paid off. Base: R99 MiSh-L (5 knobs), 963 development people.

## Models
- **QL (learned; = R99):** as now.
- **QF (one shared constant):** q fixed for everyone, q ∈ {.2, .35, .5, .65, .8, .95}; best value. 5 knobs. Tests whether learning q matters.
- **QT (per-person trait):** q_i fixed per person from the same grid; 6 knobs.
- **QD (derived from noise, R100 ρ +.27):** q_i = clip(γ0 + γ1·c_i, .05, .99), γ0 ∈ {.35, .5, .65}, γ1 ∈ {.2, .4}; best pair. 5 knobs.

## Criteria (bar 1,926; behavior = own-knob group error vs R99, common seeds; pass = CI lower ≤ 0)
1. **q is a constant:** QF within +1,926 of QL (or better) and behavior passes → drop the learning (simplest).
2. **q is derived from noise:** QD within +1,926 of the best model and better than QF by ≥ 1,926, behavior passes → no extra trait, no learning.
3. **q is a trait:** QT beats QL, QF and QD by ≥ 1,926 and behavior passes → 6th trait.
4. **q is learned (grounded as is):** QL beats QF by ≥ 1,926 and none of 2–3 hold → slow learned trust stays.
Order of preference when several hold: 1, 2, 4, 3 (fewest assumptions first).
