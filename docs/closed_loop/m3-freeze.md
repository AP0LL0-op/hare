# M3 — unit bank, dev rounds 8–10, frozen version (written Dec 10 2026, BEFORE the FINAL-2 run)

## Model (agent13.run_bank)
K fixed units. Each unit is one local learner holding the hypothesis "a segment started when I was recruited":
- Its own mean, count and squared-deviation sums. No data moves between units.
- Its noise estimate shrinks toward a broadcast global noise S with prior strength ν0. Likelihood is Student-t (df ν0+count).

Broadcasts:
- Learned global noise S (posterior-weighted residuals, forgetting .02).
- Learned hazard H = (Σ fresh-unit posterior + .05·20)/(t+20), used as hs·H.

Readout: normalized weighted sum of unit means. Each trial the weakest unit is recycled as the fresh-change unit at the new outcome. This min-weight competition is the one non-local step. Optional outlier class (rejected, see below). Leak test passed.

## Baseline made stronger first
The BOCPD prior was re-tuned on a wider dev grid (h {.01,.02,.04} × prior SD {10,20,35} × a0 {1,5,20}). Best: h .02, SD 20, a0 20, dev **18.941**, calm 8.493. The M2 tuning gave 19.278 / 7.805. This stronger version is the FINAL-2 competitor.

## Dev results (27 worlds, vs the stronger BOCPD)
- With the outlier class: mean is worse (outliers absorb real changes): hs .5 gives 20.96. With a weak outlier prior: 18.01 / calm 6.80, 21/27.
- Without the outlier class, K 3/5/8 × ν0 5/10/20 × hs .35/.5/.7: means 17.74–19.40, calm 7.12–7.93, wins 13–24/27.
- K=5 ν0 10: hs .35 gives 18.574 / 7.164 / 18 wins; hs .5 gives 18.055 / 7.329 / 22; hs .7 gives 17.777 / 7.804 / 24.
- For reference: HARE 1-node 18.484 / 7.830; M2 2-module 18.363 / 8.046.

## Frozen choice
K = 5, ν0 = 10, hs = .7, no outlier class. Dev 17.777, calm 7.804, beats the stronger BOCPD in 24/27 (calm better in 19/27).
Why: both FINAL criteria (mean, win count) are best on dev at K=5. K=8 is only 0.03 better, and fewer units is more defensible as local.

## Caveats before seeing FINAL-2
- One non-local step: recycling the weakest unit.
- Calm wins drop at hs .7 (19/27) compared with hs .5 (25/27).
- Part of the edge over BOCPD is sharing a learned noise level across segments. BOCPD restarts from a fixed prior each segment. That's a real modeling advantage, not a tuning trick, but it's where the edge comes from.
