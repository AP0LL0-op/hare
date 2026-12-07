# R62 PREREG — A principled head start for the noise layer (written before any R62 behavior/fit result)

**Why (D61 + a descriptive check of M1's own noise estimate, done before this PREREG; no behavior or fit numbers):** handing the learner
the task noise improves fit (−10.7k BIC) and population behavior (5.98 → 5.10), so the self-taught noise layer is costly. M1's estimate
σ̂/σ: first 20 trials 1.5–3.4× (2021 1.48, 2019 3.40, Loosen 2.4, B 1.5–2.0); after trial 40, 0.93–1.46 (2019 2.35); after B1 noise
switches it lags badly (after an increase .48–.54 even 21–30 trials later; after a decrease 2.1–2.3). M1 starts from a vague, large guess
(range/6) that it treats as ~1 observation, then learns at max(1/(n+2), η_min).
**Rule N (Bayesian noise with forgetting, no range-based starting guess):** σ̂² = Σ w·d² / Σ w over past errors (w = 1 − r, faded at η_min,
as M1); surprise judged with the matching Student-t predictive (ν = Σw degrees of freedom), so with little data big errors are not
over-read as changes (heavy tails) and the estimate can't collapse. Before the first error: no noise belief, nothing flagged as a change.
No new numbers; it removes one designed prior (the range-based starting noise). Everything else = M1 (hazard, gain, hold, hand noise).
Reference (not a candidate): T = M1 handed the task σ (D61).
**Disclosure:** after writing the rule, a smoke check of N's early noise ratio on 20 people per sample (2021 1.17, 2019 2.68, Loosen s1
1.24, B1 1.13) was seen — that touches P4 only; no behavior or fit numbers.
**Implementation note (before results):** "ready" requires a non-zero error seen (a zero first error gives no noise information).
**Protocol:** per-person fits M1 (R56) / N; generic = 2021-control medians; shared + population one-step and shared playing alone; R51 scoring;
old ruler; cloud.

## Criteria
- **P1 (primary, this layer's job):** summed ΔBIC (N − M1) < 0 AND population-knob group behavior better than M1 (bootstrap CI below 0).
- P2: shared one-step group ≤ 6.40 and better than M1 (CI). P3: playing alone ≤ 6.40.
- P4 (mechanism): N's σ̂/σ in the first 20 trials closer to 1 than M1's in ≥ 5/7 samples.
**Adoption:** P1 → N replaces M1's noise layer (new baseline M1N). P2/P3 are the shared bar (not required for adoption, reported).
