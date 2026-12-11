# M1e plan — far-from-guess noise levels (written Dec 10 2026, before running)

Question: is the blind observer's M1d lead due to its fixed noise guess (R/20 = 15) matching the test worlds?

## Learners (knobs FROZEN from M1d; no retuning)
HARE V0 (a = 0, k = 1), BOCPD (hazard .02, prior noise SD 5), RBO blind (σ 15, h .1), delta (α .7). RBO told (true σ and h) as the ceiling where defined.

## Test worlds (fresh seeds 120000+; 40 sessions × 400 trials)
- F1: σ 5, h .05
- F2: σ 5, h .15
- F3: σ 40, h .05
- F4: σ 40, h .15
- F5: σ switches 5 ↔ 40 every 200 trials, h .08

## Criteria (fixed now)
- Primary: mean overall test MAE across F1–F5.
- Prediction 1: HARE V0 has lower mean MAE than RBO blind.
- Prediction 2: HARE V0 has lower mean MAE than BOCPD.
- Per-world results and distance to the told ceiling reported regardless. Leak tests required.
