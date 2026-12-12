# FINAL-15 held-out set — defined Dec 12 2026, BEFORE any E2 dev round

Seeds 1600000 + 1000·j + i (j = world index 0–7, i = session 0–59), 60 sessions × 400 trials. Range 0–300, uniform jumps.
- Z1: σ 8, h .08
- Z2: σ 34, h .05
- Z3: σ alternates 9 ↔ 26 every 60 trials, h .06
- Z4: σ 16, h .05, 6% uniform outliers
- Z5: drift SD 2.5 + jumps h .03, σ 11
- Z6: σ 15, h .19
- Z7: Student-t noise (df 3, scale 9), h .07
- Z8: hazard steps .02 → .13 once at trial 200, σ 17

Learners: E2 (frozen after dev); E1 (FINAL-14 frozen); D1; B1.3; rate bank (agent18 off); BOCPD (same strong dev tuning); RBO blind; delta .3; RBO told (approximate ceiling: true σ and true h per trial; Z7 uses the t SD, scale·√3).
"On top" = E2 has the lowest mean among E2/BOCPD/RBO blind/delta AND beats BOCPD in ≥ 5/8. Reported with per-session bootstrap 95% CIs: E2 − E1 (cost of a continuous inference circuit with priors carried in ongoing activity; target: CI includes 0), E2 − D1. Side check (exploratory): H1 people with E2.
