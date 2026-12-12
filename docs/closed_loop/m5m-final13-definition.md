# FINAL-13 held-out set — defined Dec 11 2026, BEFORE any D1 dev round

Seeds 1400000 + 1000·j + i (j = world index 0–7, i = session 0–59), 60 sessions × 400 trials. Range 0–300, uniform jumps.
- W1: σ 9, h .05
- W2: σ 37, h .09
- W3: σ alternates 10 ↔ 28 every 100 trials, h .07
- W4: σ 15, h .07, 5% uniform outliers
- W5: drift SD 2 + jumps h .05, σ 13
- W6: σ 16, h .17
- W7: Student-t noise (df 4, scale 12), h .06
- W8: hazard ramps linearly .03 → .15 over the session, σ 19

Learners: D1 (frozen after dev); C2 (FINAL-12 frozen); C1; B1.3; rate bank (agent18 off); BOCPD (same strong dev tuning); RBO blind; delta .3; RBO told (approximate ceiling: true σ and true h per trial; W7 uses the t SD, scale·√2).
"On top" = D1 has the lowest mean among D1/BOCPD/RBO blind/delta AND beats BOCPD in ≥ 5/8. Reported with per-session bootstrap 95% CIs: D1 − C2 (cost of replacing the trial-level integrator with continuous millisecond LIF pools), D1 − C1. Also reported: D1 and C2 under ±0.5% recurrent mistuning on 2 worlds (robustness). Side check (exploratory): H1 people with D1.
