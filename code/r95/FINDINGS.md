# R95 — Assembled local MiSh: integration test (Dec 7 2026)

**Question.** Each swap passed alone (terms 1–4). Do they still hold together? Assembled = M1S-h with (1) a Gaussian change detector plus the
evidence-weighted admission gate on the scale trace (D87) and (3) saturating rate noise .55·√(a(1−a)) (D93); terms 2 and 4 keep M1S-h's form (R88 identity;
R94 all-or-none event). Same 4 knobs, 963 development people. PREREG.md written before runs. Sanity: the detector-only fit reproduces D87 (−151) exactly.

## Result (pre-registered)
| | Σ ΔBIC vs M1S-h | share better | by set |
|---|---|---|---|
| Gaussian detector alone (D87) | −151 | .57 | ±200 everywhere |
| saturating noise alone (D93) | −2,864 | .50 | 2019 −2,362, Loosen 2 −774; Loosen 1 +522 |
| **assembled** | **−2,677** | .49 | 2019 −2,386, Loosen 2 −893; Loosen 1/B1 +324, 2021 +226 |
- **Integration holds:** −2,677 (bar ≤ +1,926) and matched-shared behavior 6.60 vs 6.62, CI of difference [−.08, +.04].
- **Additive:** interaction +338 (< 1,926) — the parts combine independently.
- Own-median behavior worse: 5.48 vs 4.88 (+.60, CI [.22, .87]), same size as saturating noise alone (+.62); Fou1 7.65 vs 5.92.

## Caution — the own-median gap is now a pattern
It has appeared every time the noise law changed (D91 +.27, D93 +.62, R94 +.27/+.62, R95 +.60). I've called it a knob-median artifact each time; that is
plausible (per-set medians land on different grid points) but untested. It needs its own check before the lockbox: population behavior from each person's
own fitted knobs instead of set medians.

## Status
The equation-level local version ("MiSh-L") exists and fits as well as or better than M1S-h. Spec: `claude/mish-local-spec.md`.
Fitted/borrowed numbers left: κ .55 (rate noise), η .015 (trace leak), q's learning (slow trust level). Next: the own-knob behavior check, then grounding.

Files: PREREG.md, swap95.py, run95.py, analyze95.py, chart95.py/png, fits95.json, knobs95.json, sims95.json, summary95.json.
