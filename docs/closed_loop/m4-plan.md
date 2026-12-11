# M4 plan — local recruitment (excitability + lateral inhibition) — written Dec 10 2026 BEFORE any M4 run

Vincent approved the proposal (Dec 10): replace "find the minimum weight" recycling with excitability-based competition.

## Mechanism
- Each unit keeps excitability e_k, built only from its own weight history: e_k ← (1−β)·e_k + β·(−log w_k).
- On recruitment its excitability drops.
- The change signal (fresh mass) is broadcast to all units.
- Units compete through shared inhibition: a noisy winner-take-all, with the winner drawn ∝ exp(e_k/T); T = 0 means a clean WTA.
- The winner resets to the new outcome with weight = change signal.
- Everything else is unchanged from the M3 frozen bank (K5, ν0 10, hs .7).

## Checks
- Equivalence: β = 1, T = 0 must reproduce the M3 bank exactly.
- Leak test.
- Report how often the winner differs from the true minimum-weight unit.

## Dev grid
β ∈ {1, .5, .2} × T ∈ {0, .3, 1}. Pick the lowest dev mean. The locality claim needs β < 1 or T > 0 to actually differ from argmin, so a β = 1, T = 0 pick is reported as such.

## FINAL-3 held-out set (seeds 980000+, 60 sessions × 400) — run once at the end
- X1: σ 18, h .06
- X2: σ 45, h .08
- X3: σ switches 12 ↔ 45 every 60 trials, h .05
- X4: σ 20, h .05, 15% uniform outliers in alternating 100-trial blocks
- X5: drift SD 2 + jumps h .04, σ 15
- X6: σ 35, h .03
- X7: Student-t (df 4) noise, scale 18, h .06
- X8: σ ramps 40 → 12, h .06

Competitors: BOCPD strong dev tuning (h .02, prior SD 20, a0 20); the M3 bank (argmin recycling); RBO blind; delta .3; told RBO (approximate ceiling).
"On top" = local bank has the lowest non-oracle mean AND beats BOCPD in ≥5/8. I'll also report local vs argmin bank directly (the cost of locality).
