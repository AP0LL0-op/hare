# R106 — Mish with post-reset decay (pre-registered Dec 7 2026, before any R106 result; development data only)

## Idea (Vincent + Claude)
After a real change the ideal learner keeps its learning rate high for a few trials and lets it fade (relative uncertainty; Nassar 2010, McGuire 2014).
Mish resets fully and returns to its fixed rate at once. R105 (exploratory): the fair Bayesian model (RBO-S) wins more for stable learners (ρ −.15 to −.23).
Local reading: the broadcast reset leaves a fading trace that boosts the partial learning rate for a few trials.

## Models (Mish = R99 MiSh-L; same 5 per-person knobs; one group constant per family chosen on its grid; D_t = q·r = reset probability)
- **MD0 (parameter-free, "count since change"):** expected trials since a reset E_{t+1} = D_t·1 + (1−D_t)·(E_t + 1); rate a_t = max(a, 1/(E_t + 1)).
- **MD1 (count, scaled):** a_t = a + (1−a)·g/(E_t + 1), g ∈ {.5, 1, 2}.
- **MDλ (fading trace):** b_{t+1} = D_t + (1−D_t)·λ·b_t; a_t = a + (1−a)·b_t, λ ∈ {.5, .7, .85}.
In all: ordinary update u = a_t·d̃, spread c·a_t·|d̃|, hold |u|/s < θ; reset branch unchanged.

## Data (development; nothing sealed is used)
8 development sets (963) + Seow & Gillan 2020 both halves (437; opened in R105, now development). Total 1,400.

## Criteria (bar 2 BIC/person)
- **Adopt** the best variant if, on BOTH the 963 development people and the 437 Seow people: it beats Mish by ≥ 2/person AND beats the fair Bayesian
  model (RBO-S) in summed BIC; AND own-knob group behavior is not reliably worse than Mish (both datasets).
- **Partial:** beats Mish but not RBO-S (or only on one dataset) → reported, not adopted.
- Adoption is provisional until a fresh, sealed dataset confirms it.
