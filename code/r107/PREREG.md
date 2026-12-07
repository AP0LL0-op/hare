# R107 — Post-reset boost as a per-person dial vs tied to task stability (pre-registered Dec 7 2026, before any R107 result; development data only)

R106: a small shared boost (count since change, gain .5) ties the fair Bayesian model on Seow but adds nothing on the change-point tasks.
**Vincent's hypothesis: boost strength is a per-person dial set by physiology.** Alternative: the boost depends on how stable the task is.

## Models (Mish = R99 MiSh-L; boost form = R106 "count": a_t = a + (1−a)·g/(E_t + 1), E = expected trials since a reset)
- **PB (per-person dial):** g_i ∈ {0, .25, .5, 1, 2} per person (g = 0 is Mish); 6 knobs.
- **TB (task stability):** g_t = g·max(0, 1 − H_t/.1), H_t = the task's change rate on that trial (Seow stable blocks .025 → .75g; volatile .125 → 0;
  Bruckner 3 .076 → .24g; Foucault 1 .0625 → .375g; other sets 0); shared g ∈ {.5, 1, 2, 4}; 5 knobs.
Data: 963 development + 437 Seow (both halves, development). References: Mish, fair Bayesian (RBO-S), R106 shared boost (gain .5).

## Criteria (bar 2 BIC/person; behavior = own-knob group error vs Mish, pass = CI lower ≤ 0)
- **PB supported (dial):** PB beats Mish over all 1,400 by ≥ 2/person (the dial pays for itself) AND on Seow beats both Mish (≥ 2/person) and RBO-S;
  behavior passes on both datasets.
- **TB supported:** on Seow beats Mish by ≥ 2/person and beats RBO-S; on development not worse than Mish by > 2/person; behavior passes on both.
- If both pass, the one with lower total BIC over 1,400 is preferred.
- **Physiology check (reported, supports the dial reading if positive):** test–retest of g_i across Loosen sessions 1→2 (219 people): Spearman ρ with
  bootstrap CI excluding 0; and g_i's correlations with the other traits (a, θ, f, lapse, c).
