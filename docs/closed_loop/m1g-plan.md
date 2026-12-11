# M1g plan — metaplastic noise learner (written Dec 10 2026, before running)

Idea (Vincent): forgetting should depend on confidence — forget the stored noise estimate faster when there is evidence it is out of date, slower when it keeps matching. HARE has metaplasticity on the prediction side (D, τ, commit share) but not in the noise learner, whose forgetting is fixed (.015). Every fix so far lost in noise-switching worlds.

## Mechanism (local to the noise unit)
- After each trial, normalized error z = d² / (predicted error variance). If the noise estimate is right, z averages 1.
- Mismatch m = running average of (z − 1), updated with weight (1 − r) (calm trials only; rate .05).
- Forgetting η = η_min + (η_max − η_min)·min(1, |m| / c), η_min .003, η_max .1. Knob c ∈ {.3, .5, 1} (tuned globally on development data with a, k).
- Two-sided: errors consistently too big or too small both raise forgetting.
Variant M (above) vs V0 (fixed .015). One candidate only.

## Development and tuning
Same development set as M1f (17 seen world types, seeds 200000+, 12 sessions each). Global (a, k, c) for M; global (a, k) for V0 (as M1f).

## Held-out test (fresh seeds 400000+, 40 sessions × 400 trials)
- H1: σ switches 6 ↔ 35 every 120 trials, h .05
- H2: σ ramps slowly from 8 to 40 across the session, h .05 (slow change — guards against overconfident lock-in)
- H3: constant σ 25, h .05 (no harm when noise is stable)
- H4: regime blocks of 70 (clean h .1 vs h .02 + 20% outliers), σ 20
- H5: σ 50, h .15

## Criteria (fixed now)
- M adopted if mean held-out MAE < V0 AND not worse than V0 by more than 2% on any held-out world.
- Report HARE (adopted version) vs BOCPD (frozen: hazard .02, prior SD 5) on the held-out mean. Leak test and "M with η fixed at .015 ≡ V0" equivalence check required.
