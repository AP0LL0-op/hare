# R101 — Is the learning rate derivable from a person's noise level? (pre-registered Dec 7 2026, before any R101 result)

## Why
R100: noisier people learn more slowly (ρ −.38, fitting null ≈ 0); D90: slope of rate on noise ≈ −.36, close to the optimal-compensation slope −.27.
If a = g(c), MiSh-L loses one per-person trait (5 → 4).

## Models (MiSh-L as in R99: Gaussian detector + gate, proportional noise c_i, all-or-none reset, f/θ adapted, lapse; 963 development people)
- **AS2 (baseline, 5 knobs: a, c, θ, f, lapse)** — R99 fits.
- **DL (rate from noise, empirical):** a_i = clip(β0 + β1·c_i, .05, .99); 4 knobs (c, θ, f, lapse); group constants β0 ∈ {.70, .75, .80, .85},
  β1 ∈ {−.27, −.36, −.50}; best pair by summed BIC.
- **DO (rate from noise, theory slope):** as DL with β1 fixed at −.27 (optimal compensation); best β0.

## Criteria (summed BIC; bar 1,926)
- **Derivable:** best of DL/DO within +1,926 of AS2 AND own-knob behavior not reliably worse than AS2 (bootstrap CI lower ≤ 0; common seeds with R99).
- **Partly:** worse than AS2 by > 1,926 but better than M1S-h (U) — the link is real but a keeps independent information.
- **Not derivable:** otherwise. Also reported: share of people for whom DL beats AS2; implied a vs fitted a correlation.
