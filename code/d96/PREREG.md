# D96 — Is the own-median behavior gap a median artifact? (pre-registered Dec 7 2026, before any D96 result)

## Background
Population ("own medians") behavior got worse every time the rate-noise law changed (D91 +.27, D93 +.62, R94, R95 +.60), while matched-shared behavior
stayed equal. Hypothesis (Vincent): set medians of coarse-grid knobs are skewed or miss structure, so simulating "the median person" misrepresents the group.

## Test
Simulate **every person with their own fitted knobs** under each model (one-step sims, 20 reps, common seeds per person across models); group error per
set as before (7 sets mean; Fou1 reported separately). Models: M1S-h (U), additive (E25), saturating (B55), assembled MiSh-L (AS). Bootstrap 1000 by people.

## Criteria (for AS and B55 vs M1S-h)
- **Artifact supported:** own-knob gap not reliably worse (CI lower ≤ 0) AND smaller than one third of the median gap (< .20 for AS).
- **Real cost:** CI excludes 0 and gap ≥ .30 → the saturating law genuinely worsens group behavior.
- Otherwise: partial (some of the gap is real).
Secondary: knob distributions per model (share of people at each grid value of f and θ) to show where medians jump.
