# FINAL-14 held-out set — defined Dec 12 2026, BEFORE any E1 dev round

Seeds 1500000 + 1000·j + i (j = world index 0–7, i = session 0–59), 60 sessions × 400 trials. Range 0–300, uniform jumps.
- Y1: σ 10, h .06
- Y2: σ 30, h .06
- Y3: σ ramps 8 → 32 linearly over the session, h .06
- Y4: σ 13, h .06, 4% uniform outliers
- Y5: drift SD 1.2 + jumps h .05, σ 15
- Y6: σ 12, h .14
- Y7: Laplace noise scale 11, h .07
- Y8: hazard alternates .03 ↔ .12 every 80 trials, σ 18

Learners: E1 (frozen after dev); D1 (FINAL-13 frozen); C2; B1.3; rate bank (agent18 off); BOCPD (same strong dev tuning); RBO blind; delta .3; RBO told (approximate ceiling: true σ and true h per trial; Y7 uses the Laplace SD, scale·√2).
"On top" = E1 has the lowest mean among E1/BOCPD/RBO blind/delta AND beats BOCPD in ≥ 5/8. Reported with per-session bootstrap 95% CIs: E1 − D1 (cost of holding unit memory in limited synapses and excitability; target: CI includes 0), E1 − C2. Side check (exploratory): H1 people with E1.
