# D90 — Can c (update jitter, .45) be derived? A screen of candidate routes (pre-registered Dec 6 2026, before any D90 result)

Context: c is the CV of the update (y ~ N(u, (c·u)² + z0²)); R80: removing it costs ~150k BIC; R89: constant-CV form beats √|u|; research report
(research-c-update-noise.md): plausible level, no published derivation. Vincent: "this has to be derivable." Data: 8 development sets (963 people), original
M1S-h code. Foucault exp 2 not used.

## T1 — Is c a byproduct of another knob? (route 1)
Free c per person (5th knob; grid .15 .25 .35 .45 .6 .8 1.0), other knobs on the usual grids.
- Report: ΔBIC (5 knobs) vs M1S-h; c medians by dataset; within-dataset Spearman ρ of c with a, θ, f, lapse; Loosen session 1–2 test–retest of c.
- **Null baseline (recovery):** 20 people per set (160) simulated one-step from their own M1S-h fits with c = .45 for everyone, refit with free c. The ρ's
  in the null are pure estimation trade-offs.
- **Promising if:** some |ρ| ≥ .5 in real data AND it exceeds the null ρ for the same pair by ≥ .3 (sign compared). A negative c–f link that the null also shows
  counts as trade-off, not a finding.
- Also flagged: c dataset medians tracking task statistics (hazard, noise) → feeds route 2.

## T2 — Is c ≈ .45 optimal for the task, and does jitter raise the best rate? (routes 2 and 3)
Closed-loop play (M1S-h playing each person's outcome sequence with its own predictions; hard hold), population knobs (R84 per-set medians) except a and c,
grid a ∈ {.3 .45 .6 .7 .8} × c ∈ {0 .15 .3 .45 .6 .8 1.0}; 40 people per set (all if fewer; fixed sample), 3 plays each, same seeds across cells.
Accuracy = mean |outcome − prediction| on scored trials (as R75).
- **Route 2 promising if:** at each set's population a, the accuracy-optimal c lies in [.3, .6] in ≥ 5/8 sets AND c = 0 is worse than the optimum by
  ≥ 1% of accuracy (noise actually helps).
- **Route 3 promising if:** the accuracy-optimal a rises with c (optimal a at c = .45 minus at c = 0 ≥ .15, mean over sets) AND at c = .45 it is within .1 of
  people's population a.
- If accuracy is best at c = 0 everywhere, route 2 fails (jitter is a cost, not a solution); route 3 is read from the a-optimum shift alone.

## T4 — Count-based gain ("chemical pulse") vs Gaussian gain (route 4)
If the update gain is set by a count of discrete events, the gain is Gamma-distributed (mean 1, CV c; shape k = 1/c²; can't go negative; right-skewed, skew = 2c).
M1S-h's Gaussian gain is symmetric. Predictive check (no new knobs; each person's own M1S-h fit; c = .45 for both):
one-step sims, 20 reps; target = distribution of update ratio y/d on mid-surprise CP trials (1.5 ≤ |d|/σ < 4; few jumps), 10 bins over [−.5, 1.5]
(+ tails), per dataset; error = mean |model − people| over bins (×100), averaged over 8 sets; bootstrap CI over people of (gamma − Gaussian).
- **Route 4 promising if:** gamma closer (CI wholly below 0). Reading: an update gain built from ~N = 1/c² ≈ 5 discrete events fits the shape better.
- Gaussian closer (CI above 0) → count-based gain not supported by shape. Otherwise inconclusive.

## Not a free derivation (reported only)
Energy/precision trade-off: needs an energy price. From T2's accuracy-vs-c curve, report where the curve's slope flattens (how much accuracy each halving of c
buys) as context, not a criterion.

## Ranking rule (pre-declared)
Routes ranked by: (1) passing their criterion, (2) whether the result removes c as a free value (2/3 do; 1 moves it to another knob; 4 reinterprets it as
an event count), (3) effect size. Report all, including fails.

## Addendum (before any D90 result): equation audit for route 3
Simple case (target follows a random walk, process variance q, observation noise r, update gain a(1+cξ)): steady-state squared error
P = (a²(1+c²)·r + q) / (2a − a²(1+c²)). Gain jitter enters as a²(1+c²), so it penalizes large gains: the accuracy-optimal mean gain *falls* with c
(roughly a* ≈ K/(1+c²), K the Kalman gain). So in the simple case, jitter predicts **lower** best rates, not the 2× higher rates people show. T2 checks
whether M1S-h's extra machinery (change detection, holds, perception noise, the self-inflating noise estimate) reverses this; if not, route 3 fails on
first principles as well as in simulation.
Literature check (before results): Findling & Wyart 2024 (Sci Adv) verified: human Weber fraction ζ (noise SD = ζ·|PE|) median 0.25 [0.19, 0.34] (lab, n = 29),
0.37 [0.21, 0.52] (online, n = 198); noisy RNNs 0.20 [0.18, 0.23]; ~30% of fitted noise attributable to deterministic biases.
