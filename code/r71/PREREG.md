# R71 — A principled base learning rate (written before any R71 result, Dec 5 2026)

## Why
D70: the fixed base rate a (ordinary step = a·d) is 82% of the shared-vs-population gap; per-population a tracks the task hazard (r .67) at ~2× the
normative rate. Literature: normative ordinary rate = relative belief uncertainty τ (Nassar 2010/2012), which depends on hazard and noise; Weber-scaled
computation noise (sd ∝ |prediction error|; Findling 2019, 2021) adds to belief uncertainty and so raises the rate. Worked out on paper before running:
with noise sd ζ|δ| and no change points, τ settles at τ* = ζ.

## Variants (everything else = M1N; each replaces the per-person a by ONE per-person knob, so 4 knobs as before)
- **A1 — scaled uncertainty:** a_t = min(1, κ·τ_t), τ from the reduced-Bayesian update (Nassar 2012) with the learner's own r_t and σ̂, τ = .5 at each block start
  (block starts are visible to people). Knob κ (grid .75–5).
- **A2 — scaled hazard average:** a_t = min(1, κ·Ē(H_t)), Ē(H) = −H ln H/(1 − H) = mean ideal post-reset rate for the learner's own hazard H_t. Knob κ.
- **A3 — computation noise sets the rate:** belief uncertainty also grows by the learner's own computation noise, V' = Ωσ² + (1−Ω)(τσ² + ζ²δ²) + Ω(1−Ω)(δ(1−τ))²,
  a_t = τ_t; the same noise sets the update spread in place of c·u: sd = √((floor·σ̂)² + (ζδ)²). Knob ζ (grid .1–1). Removes c and a together.
- **A4 — as A3 for the rate, but spread kept as M1N (c·u, c .45).** Knob ζ.

## Criteria (original R51 scoring; per-person fits; shared knobs = 2021-control medians)
- **P1 adopt:** summed ΔBIC vs M1N ≤ 0 AND shared one-step behavior (mean of 7 sets) below M1N's (recomputed, same seeds) with bootstrap 95% CI < 0.
  If several pass, the lowest shared behavior is adopted.
- **P2 transfer:** on Foucault exp 1 (used once, R69; semi-held-out for this mechanism) shared behavior below M1N's 9.39 with bootstrap CI < 0.
- Reported: per-set medians of the new knob vs a's (does it vary less across populations?), population-knob behavior, ΔBIC by set.

## Peeks
D70 numbers and the paper derivation above. No R71 output seen.

Smoke check disclosed: each variant fit on one 2021 person (finite fits; BICs seen for that person only).
