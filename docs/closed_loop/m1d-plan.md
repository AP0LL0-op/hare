# M1d plan — self-tuning commit share, tested on new worlds (written Dec 10 2026, before running)

## Change being tested
The commit share's forgetting rate is currently a tuned knob (best .015 in clean worlds, .05–.1 when outliers/regimes vary). Candidates:
- V0: single commit share, forgetting .015 (current default).
- V1: two commit shares (forgetting .015 and .1), q = their average.
- V2: two commit shares; each is scored locally on the commit evidence it predicts (faded squared error of q against "did the jump pay off"); q = loss-weighted mix (softmax of −loss/T, T = .05). Only local scalars.

## Tuning (training worlds only)
ONE global setting per learner (a, k for HARE variants; hazard and prior for BOCPD), chosen on the training sessions of the 7 existing worlds (cp ×4, noise switch, mixed, regime), minimizing mean MAE across those worlds. No per-world tuning. Knobs then frozen.

## Test worlds (new; fresh seeds 90000+; 40 sessions × 400 trials each)
- N1 drift only: random walk SD 3, no jumps, σ 10.
- N2 hazard switch: h alternates .02 / .2 every 200 trials, σ 15.
- N3 heavy-tailed noise: Student-t (df 3) noise, scale 10, h .05.
- N4 regime variant: blocks of 60 trials; clean h .1 vs h .02 with 25% outliers, σ 15.
- N5 in-between clean world: σ 15, h .08.

## Learners scored
HARE V0, V1, V2 (agent mode: core + τ); RBO blind (σ = R/20, h .1); BOCPD (globally tuned); delta (globally tuned α). RBO told only where a single true σ and h exist (N5) as the ceiling reference.

## Criteria (fixed now)
- Primary: mean test MAE across N1–N5.
- "Self-tuning works" if V2 (or V1) has lower mean test MAE than V0 AND is not worse than V0 by more than 2% on any single world.
- "HARE beats the learning Bayesian on unseen worlds" if the best pre-specified HARE variant (V2; fall back to V0 if V2 fails the criterion above) has lower mean test MAE than BOCPD. Per-world results reported regardless.
- All learners must pass the look-ahead leak test.
