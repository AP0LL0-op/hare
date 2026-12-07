# R102 — Grounding η (trace fade rate) in MiSh-L (Dec 7 2026)

Pre-registered (PREREG.md). η sets how fast the error-scale traces and q's payoff counter forget (.015 ≈ 67-trial memory). Base: R99 MiSh-L. Run on Vincent's PC (241 s).
Sanity: η = .015 reproduces R99 exactly.

## Result — η stays a constant (pre-registered outcome 3)
- **Shared η:** .015 is the best grid value (.005 +1,085; .01 +223; .03 +404; .06 +3,406). The borrowed value is now a checked, best-fitting constant.
- **Set by the task** (η = noise changes per trial; no parameter): **+2,592**, worse; worst exactly where it should help (Foucault, noise changes ~80×: +1,233).
- **Per-person trait** (6th knob): +378 vs MiSh-L — doesn't pay for itself (though 2,214 better than the task version). Behavior slightly better (−.07, CI
  [−.15, −.01]). Per-person values pile at the grid ends (.005 or .06) and don't track the task (ρ .03); Foucault people mostly pick the slowest (.005).
  Reads as weak identifiability per person, not a real trait.

## What it means
- η is a constant of the learner, not of the task: about a 67-trial memory for error size, same across tasks with very different volatility. In the "−70 mV"
  sense it's a number to measure (a trace time constant), not derive from the environment.
- MiSh-L unchanged: 5 traits, one checked constant (η .015). q's counter shares η; q's form is next.

Files: PREREG.md, swap102.py, run102.py, results102.json (PC), analyze102.py, summary102.json, chart102.py/png; r102_pc.zip = PC package.
