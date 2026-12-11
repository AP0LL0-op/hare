# M1f plan — fix the high-noise feedback loop (written Dec 10 2026, before running)

## Diagnosis (σ 40, h .05, stable trials > 20 after a change; HARE V0, a = 0, k = 1)
Learned noise 32.9 (true 40); hazard estimate H .30 (true .05); mean change belief r .22; τ .29; learning rate .35. At σ 10 all fine (noise 10.3, r .02). Mechanism: excluding probable changes from the noise estimate shrinks it → more false alarms → inflated hazard → more exclusion. Same collapse pattern as D134's learned-noise gate.

## Candidates (each local)
- X1: noise learner excludes only committed changes: weight 1 − D instead of 1 − r.
- X2: hazard counter with a prior (pseudo-counts: hazard .1 with strength 20).
- X3: slower noise forgetting (.005 instead of .015).
- X4: noise conversion uses HARE's own uncertainty: σ² = S·(1 − τ) instead of the fixed factor .85.
- Combinations: X1+X2, X1+X4, X1+X2+X4, X1+X2+X3+X4.

## Development and tuning
Development worlds = all worlds seen so far (7 training worlds, N1–N5, F1–F5) with NEW seeds (200000+), 12 sessions each. For each candidate, one global (a, k) from the usual grid, chosen by mean development MAE. Candidate ranking on development data only.

## Held-out test (fresh seeds 300000+, 40 sessions × 400 trials)
- G1: σ 20, h .03
- G2: σ 60, h .1
- G3: σ switches 8 ↔ 30 every 150 trials, h .06
- G4: regime blocks of 80 (clean h .1 vs h .02 + 20% outliers), σ 30
- G5: σ 12, h .2
Scored: V0 (current), the best development candidate (one, chosen before test), BOCPD (M1d frozen knobs: hazard .02, prior SD 5), RBO blind (σ 15, h .1), RBO told ceiling where defined.

## Criteria (fixed now)
- The chosen candidate is adopted if its mean held-out MAE is lower than V0's AND it is not worse than V0 by more than 2% on any held-out world.
- Report HARE (adopted version) vs BOCPD on the held-out mean. Leak tests required.
