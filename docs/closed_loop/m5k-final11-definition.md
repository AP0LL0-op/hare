# FINAL-11 held-out set — defined Dec 11 2026, BEFORE any C1 dev round

Seeds 1200000 + 1000·j + i (j = world index 0–7, i = session 0–59), 60 sessions × 400 trials. Range 0–300, uniform jumps.
- T1: σ 7, h .07
- T2: σ 40, h .05
- T3: σ ramps 30 → 8 linearly over the session, h .07
- T4: σ 12, h .08, 6% uniform outliers
- T5: drift SD 2.5 + jumps h .02, σ 12
- T6: σ 18, h .20
- T7: Student-t noise (df 3, scale 10), h .06
- T8: hazard alternates .02 ↔ .14 every 50 trials, σ 15

Learners: C1 (frozen after dev); B4 (FINAL-10 frozen); B2.1; B1.3; rate bank (agent18 off); BOCPD (same strong dev tuning); RBO blind; delta .3; RBO told (approximate ceiling: true σ and true h per trial; T7 uses the t SD, scale·√3).
"On top" = C1 has the lowest mean among C1/BOCPD/RBO blind/delta AND beats BOCPD in ≥ 5/8. Reported with per-session bootstrap 95% CIs: C1 − B4 (cost of circuit recruitment; target: CI includes 0), C1 − B1.3. Side check (exploratory): H1 people with C1.
