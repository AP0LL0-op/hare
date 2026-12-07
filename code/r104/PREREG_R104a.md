# R104a — Build + validate the standard model (reduced Bayesian observer) before the sealed test (pre-registered Dec 7 2026; development data only)

Model (Nassar et al. 2010/2012 reduced Bayesian observer, in our one-step framework): change-point probability Ω_t = H·U / (H·U + (1−H)·N(d_t; 0, σ²/(1−τ_t))),
σ = k·(recorded noise SD); learning rate α_t = Ω_t + (1−Ω_t)·τ_t; relative uncertainty τ_{t+1} = (Ωσ² + (1−Ω)τσ² + Ω(1−Ω)(d(1−τ))²) / (same + σ²), τ_1 = .5.
Response y ~ N(α_t·d_t, (c·α_t·d_t)² + z0²) (wrapped on circular tasks), lapse π (y = 0). 4 per-person knobs: H ∈ {.02,.05,.1,.2,.35}, k ∈ {.75,1,1.5,2,3},
c ∈ {.15,.3,.45,.7,1}, π (standard lapse grid). No hold rule (as published).

## Validation gate (must pass before RBO enters the sealed test)
1. Fits on all 963 development people run without errors; report ΔBIC vs M1S-h and MiSh-L (no criterion; expected worse — that is not a failure).
2. Knob recovery (data simulated from each person's fitted RBO knobs on their own errors, refit): Spearman ρ ≥ .7 for H, k, c.
3. Model recovery on 200 people (fixed random subset): data simulated from RBO → RBO beats MiSh-L for ≥ 80%; simulated from MiSh-L → MiSh-L beats RBO for ≥ 80%.
If 2 or 3 fails: report it, fix only the implementation (not the criteria), re-run once; if it still fails, RBO is reported as "not identifiable here" and excluded.

Amendment (before any validation run; implementation check on one development person showed best values at the grid edges): grids widened to
H ∈ {.02,.05,.1,.2,.35,.5,.7,.9}, k ∈ {.5,.75,1,1.5,2,3,5}, c ∈ {.15,.3,.45,.7,1,1.5}. Criteria unchanged.
