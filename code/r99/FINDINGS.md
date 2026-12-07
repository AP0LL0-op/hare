# R99 — MiSh-L re-assembled with per-person rate noise (Dec 7 2026)

**Question.** R98 made rate noise a per-person trait. Does the local version still hold with it? Assembled: Gaussian change detector + evidence-weighted
scale gate (D87), proportional noise with per-person c (R98), all-or-none reset (R94), f/θ in adapted units (R88), lapse; 5 knobs. 963 development people.
PREREG.md before the run. **First round run on Vincent's PC** (all cores; package r99_pc.zip, smoke-tested in the cloud first); analysis in the cloud.

## Result (pre-registered)
| | Σ ΔBIC | share better |
|---|---|---|
| MiSh-L vs M1S-h | **−9,074** | .52 (better in every set: −263 … −2,579) |
| MiSh-L vs per-person noise on M1S-h's detector | +117 | .55 |
| parts: detector −151, per-person noise −9,191; interaction | +269 | |
- **Integration holds:** −9,074 and own-knob behavior 4.00 vs 4.08 (−.08, CI [−.28, +.11]). **Detector swap holds** with trait noise (+117). **Additive.**
- Person c estimates agree with the M1S-h-detector fits for 92% of people; median c .35.
- Behavior by set: better in Nassar 2019 (−1.3), Loosen 1–2, Fou1; worse in Bruckner 1–2 (+.4, +.7) — the Bruckner gap persists (see D97's partial-move
  misfit, present in every model).

## Status
MiSh-L (equation level) is assembled and validated: 5 per-person traits (a, θ, f, lapse, c), borrowed constant η (.015), q's learning rule open.
Next options: what sets a person's c (reframed derivation); ground η and q; Bruckner partial-move misfit; then the sealed test (needs LEDGER.json).

Files: PREREG.md, swap99.py, run99.py, results99.json (from the PC), analyze99.py, summary99.json, chart99.py/png; r99_pc.zip = PC package.
