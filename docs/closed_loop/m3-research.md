# M3 research: why BOCPD still matches HARE, before any fix (Dec 10 2026)

Vincent (Dec 10, after M2): "Research heavily first before any fixes." No fixes were run in this phase, only diagnostics on DEV worlds (27 types, seeds 500000+). The M2 FINAL set (Z1–Z8) is used up and was not used here.

## 1. Literature (what's relevant)
- **Wilson, Nassar & Gold 2013 (PLoS CB), mixture of delta rules.** BOCPD approximated by a few fixed-rate delta nodes. Change mass goes to the shortest node, no-change mass flows to longer nodes. Going from 1 to 2 nodes is the biggest gain; 3 is near the limit for fitting humans. The approximation still loses to full Bayes (Gaussian MSE 16.4 vs 13.9). It assumes **known** noise.
- **Liakoni et al. 2021 (Neural Comput), Bayes Factor Surprise.** S_BF = P(y; prior)/P(y; current belief); rate γ = mS/(1+mS). Their VarSMiLe is a single-memory rule, close to exact Bayes. pf20 (20 particles) and MP20 (keep the 20 most-weighted run lengths) are near-optimal. pf1 is clearly worse. Again known σ only. Biological plausibility is asserted, not tested.
- **Piray & Daw 2021/2024.** Joint learning of stochasticity and volatility (Rao-Blackwellized particle filter, ~100 particles). Key lesson: a learner with one noise source misreads noise as change. The cue that separates them is temporal structure (change makes outcomes covary).
- **Robust BOCPD (Knoblauch et al. 2018; Altamirano et al. 2023).** Standard BOCPD calls outliers change points. Robust versions down-weight outliers. This is where HARE already wins (mixed, regime, N4).
- **D-REX (Skerritt-Davis & Elhilali 2018).** BOCPD with unknown mean and variance and a memory cap (m ≈ 10–30 samples) fits human listeners.
- **FitzGerald et al. 2020.** Finite retrospective inference (fixed-lag smoothing) as bounded rationality: revising a few past steps buys much of the accuracy of full hindsight.

## 2. Diagnostics (dev worlds)
| Learner | Dev mean | Calm |
|---|---|---|
| HARE 1-node best (round 5) | 18.484 | 7.830 |
| BOCPD full | 19.278 | 7.805 |
| BOCPD MP-1 / 2 / 3 / 5 / 10 / 20 | 67.8 / 33.2 / 21.9 / 19.55 / 19.29 / 19.28 | 57.8 / 20.6 / 10.2 / 7.90 / 7.84 / 7.82 |
| BOCPD told true noise | 17.948 | 7.645 |
| BOCPD with one shared noise estimate | 23.192 | 7.937 |
| Segment oracle (knows change times only) | 13.923 | 5.721 |
| HARE, floor fixed .03 / .01 (no adaptive floor) | 18.583 / 18.586 | 7.342 / 7.345 |

Findings:
1. **The per-world pattern is consistent.** HARE wins where there are outliers, drift or frequent changes (mixed, regime, N1, N4, reg20/30, s5, s12/.2, s50/.15). It loses calm-stretch precision in clean Gaussian worlds: cp25/.05 calm 6.24 vs 4.59; s40/.05 10.75 vs 8.29; sw5-40 8.29 vs 5.55.
2. **In clean worlds, noise and hazard are learned correctly.** Noise estimate/true is 0.95–1.06, end hazard is about the true value, and false alarms are rare (≤0.5 per 100 calm trials). Yet the calm learning rate sits around .15, where ~.03–.05 is ideal.
3. **Two causes keep the rate high.**
   - (a) The adaptive floor settles at ~.11–.12, because the post-change lag pushes it up. Removing the floor cuts calm error (7.83 → 7.34, now better than BOCPD's 7.81 on dev overall) but hurts drift worlds (N1 5.03 → 6.50).
   - (b) Even with no floor, clean-world calm is still worse than BOCPD. Cause: τ is re-inflated each trial by the small change belief D (steady state τ ≈ √(injected D)).
4. **The structural reason behind (b).** HARE/RBO collapses "maybe a change just happened" into one Gaussian immediately, so later calm outcomes can't take that uncertainty back. BOCPD keeps the hypotheses separate and discards them in hindsight. This is consistent with the told RBO's calm being worse than BOCPD's (M2 FINAL: 9.54 vs 7.36). BOCPD needs about 5 run-length hypotheses to keep its accuracy; 3 is not enough (calm 10.2).
5. **Noise-switch worlds are a separate problem.** When noise jumps up, the noise estimate lags and false alarms reach 4–9 per 100 calm trials (sw5-40, sw6-35, regime). This is the Piray & Daw misattribution problem.
6. **Big headroom.** Knowing only the change times gives 13.9 (vs 18.5). Telling BOCPD the true noise gains only 1.3. So the gains are in deciding *when* a change happened, more than in learning the noise.
7. **Inconclusive:** my Wilson-style node bank, built only from the main text (supplement not read), got worse with more nodes (K3 19.9 → K18 24.8). That's likely my implementation, not the method. I'm not drawing conclusions from it.

## 3. Hypotheses for fixes (not yet run)
- **H1, delayed uncertainty injection ("hindsight τ").** Keep the immediate mean jump, but hold the change belief in a pending trace. Add it to τ only as far as the next 1–3 outcomes confirm it (HARE's existing g/commit signal, applied per event instead of as a learned average). This targets cause 3b, and fits FitzGerald's finite retrospection. Local: one extra trace.
- **H2, floor from the right signal.** Drive the floor by whiteness measured only on stretches HARE believes are calm (e.g., only when τ is small and the pending trace is empty). Or drop the floor and handle drift through the hazard/τ path. Targets cause 3a without losing drift.
- **H3, two noise timescales.** A fast and a slow noise estimate. When the fast one exceeds the slow one, use the larger in the change likelihood (a noise rise shouldn't look like a change). Targets finding 5 (Piray & Daw lesson).
- **H4, (if H1–H3 aren't enough) a small run-length mixture (4–5 nodes)** using HARE's learned noise and hazard, keeping HARE's outlier robustness. MP-5 shows 5 nodes is about what's needed.

## 4. Discipline for M3
- Dev rounds only on DEV. The kept rule must improve dev mean AND calm, with leak and equivalence checks.
- New held-out set **FINAL-2**, defined now, before any M3 fix runs. Run once at the end. Seeds 950000+, 60 sessions × 400 trials:
  - Y1: σ 20, h .04
  - Y2: σ 30, h .12
  - Y3: σ switches 10 ↔ 40 every 80 trials, h .05
  - Y4: σ 15, h .06, 10% uniform outliers throughout
  - Y5: drift SD 3 + rare jumps h .02, σ 10
  - Y6: σ 55, h .05
  - Y7: Laplace noise scale 12, h .07
  - Y8: σ ramps 10 → 35, h .04
- "On top" criterion, unchanged from M2: lowest mean among non-oracle learners AND beats dev-tuned BOCPD in ≥5/8 worlds.
