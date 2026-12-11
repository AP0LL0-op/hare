# FINAL-9 held-out set — defined Dec 11 2026, BEFORE any B3 dev round

Seeds 1000000 + 1000·j + i (j = world index 0–7, i = session 0–59), 60 sessions × 400 trials. Range 0–300, uniform jumps.
- R1: σ 10, h .06
- R2: σ 35, h .08
- R3: σ alternates 8 ↔ 30 every 80 trials, h .05
- R4: σ 15, h .06, 4% uniform outliers
- R5: drift SD 2 + jumps h .03, σ 10
- R6: σ 20, h .15
- R7: Student-t noise (df 4, scale 14), h .06
- R8: hazard .03 for trials 1–200, .12 for trials 201–400, σ 16

Learners: B3 (frozen after dev); B2.1 (FINAL-8 frozen); B1.3; rate bank (agent18 off); BOCPD (same strong dev tuning); RBO blind; delta .3; RBO told (approximate ceiling: true σ and true h per trial; R7 uses the t SD, scale·√2).
"On top" = B3 has the lowest mean among B3/BOCPD/RBO blind/delta AND beats BOCPD in ≥ 5/8. Also reported with per-session bootstrap 95% CIs: B3 − B2.1 (cost of learned synapses), B3 − B1.3, B3 − rate bank. Side check (exploratory): rerun H1 (Nassar 2021 people) with B3.
