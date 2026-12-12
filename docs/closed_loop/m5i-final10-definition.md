# FINAL-10 held-out set — defined Dec 11 2026, BEFORE any B3.1 dev round

Seeds 1100000 + 1000·j + i (j = world index 0–7, i = session 0–59), 60 sessions × 400 trials. Range 0–300, uniform jumps.
- S1: σ 12, h .05
- S2: σ 28, h .10
- S3: σ alternates 6 ↔ 24 every 120 trials, h .06
- S4: σ 16, h .05, 5% uniform outliers
- S5: drift SD 1 + jumps h .05, σ 14
- S6: σ 9, h .18
- S7: Laplace noise scale 10, h .05
- S8: hazard ramps linearly .12 → .02 over the session, σ 20

Learners: B3.1 (frozen after dev); B3 (FINAL-9 frozen); B2.1; B1.3; rate bank (agent18 off); BOCPD (same strong dev tuning); RBO blind; delta .3; RBO told (approximate ceiling: true σ and true h per trial; S7 uses the Laplace SD, scale·√2).
"On top" = B3.1 has the lowest mean among B3.1/BOCPD/RBO blind/delta AND beats BOCPD in ≥ 5/8. Also reported with per-session bootstrap 95% CIs: B3.1 − B2.1 (target: CI includes 0), B3.1 − B3, B3.1 − B1.3, and calm-stretch error. Side check (exploratory): H1 people rerun with B3.1.
