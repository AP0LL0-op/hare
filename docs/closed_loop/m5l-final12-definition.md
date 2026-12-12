# FINAL-12 held-out set — defined Dec 11 2026, BEFORE any C2 dev round

Seeds 1300000 + 1000·j + i (j = world index 0–7, i = session 0–59), 60 sessions × 400 trials. Range 0–300, uniform jumps.
- V1: σ 11, h .09
- V2: σ 33, h .07
- V3: σ steps 25 → 9 once at trial 200, h .06
- V4: σ 14, h .06, 4% uniform outliers
- V5: drift SD 1.5 + jumps h .04, σ 16
- V6: σ 13, h .16
- V7: Laplace noise scale 9, h .08
- V8: hazard steps .14 → .03 once at trial 200, σ 17

Learners: C2 (frozen after dev); C1 (FINAL-11 frozen); B4; B1.3; rate bank (agent18 off); BOCPD (same strong dev tuning); RBO blind; delta .3; RBO told (approximate ceiling: true σ and true h per trial; V7 uses the Laplace SD, scale·√2).
"On top" = C2 has the lowest mean among C2/BOCPD/RBO blind/delta AND beats BOCPD in ≥ 5/8. Reported with per-session bootstrap 95% CIs: C2 − C1 (cost of a spiking neuromodulator organ; target: CI includes 0), C2 − B1.3. Side check (exploratory): H1 people with C2.
