# R104b — Build + validate a fair standard model: Bayesian learning engine + MiSh-L's response stage (pre-registered Dec 7 2026; development data only)

Why: R104a — the textbook reduced Bayesian observer (RBO) passed validation but fits terribly (+520k BIC vs MiSh-L; settings pile at the extremes), because it
has no hold rule and no steady rate. Vincent approved a fair version so the sealed test compares learning engines with the response stage matched.

**RBO-S:** learning rate α_t from the RBO (hazard H, noise scale k; scale s_t = k·recorded noise SD) feeding MiSh-L's response stage: perceived error
d̃ = d + f·s·ε, u = α_t·d̃, hold if |u|/s < θ, spread c·|u| (+ z0), lapse π. 6 knobs: H ∈ {.05,.1,.2,.35,.5,.7,.9}, k ∈ {.5,.75,1,1.5,2,3}, c ∈ {.15…1.0}
(MiSh-L grid), θ, f, π (MiSh-L grids). Graded (no all-or-none jump branch) — that is the RBO's own design.

Validation gate (same as R104a): fits run on all 963; knob recovery ρ ≥ .7 for H, k, c, θ, f; model recovery on the same 200 people ≥ 80% both ways vs MiSh-L.
Report ΔBIC vs MiSh-L and M1S-h (no criterion). If it passes, RBO-S joins the sealed test alongside the textbook RBO; P2 applies to both.
