# FINAL-8 held-out set — defined Dec 10 2026, BEFORE any B2.1 dev round

Seeds 999000 + 1000·j + i (j = world index 0–7, i = session 0–59), 60 sessions × 400 trials. Range 0–300, uniform jumps.
- P1: σ 6, h .04
- P2: σ 45, h .06
- P3: σ steps 12 → 35 once at trial 200, h .06
- P4: σ 18, h .07, 3% uniform outliers
- P5: drift SD 1.5 + jumps h .04, σ 12
- P6: σ 25, h .12
- P7: Laplace noise scale 12, h .07
- P8: hazard ramps linearly .02 → .20 over the session, σ 18

Learners: B2.1 (frozen after dev); B2 (FINAL-7 frozen); B1.3; rate bank (agent18 off); BOCPD (same strong dev tuning); RBO blind; delta .3; RBO told (approximate ceiling: true σ per trial; P8 uses the true h per trial).
"On top" = B2.1 has the lowest mean among B2.1/BOCPD/RBO blind/delta AND beats BOCPD in ≥ 5/8. Also reported: B2.1 − B1.3 (cost of LIF dynamics; target: CI includes 0) and B2.1 − B2.
