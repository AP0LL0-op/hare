# D96 — Is the own-median behavior gap a median artifact? (Dec 7 2026)

**Question.** Population behavior from set-median knobs got worse every time the rate-noise law changed (D91–R95), while matched-shared behavior stayed equal.
Vincent's hypothesis: set medians of coarse-grid knobs are skewed or miss structure. Test: simulate **every person with their own fitted knobs** (one-step sims,
20 reps, common seeds across models). PREREG.md written before the run.

## Result (pre-registered)
| model | own-knob group error | gap vs M1S-h (CI) | gap with set medians |
|---|---|---|---|
| M1S-h | 4.08 (medians: 4.88) | — | — |
| additive .25 | 4.31 | +.23 [.02, .39] | +.27 |
| saturating .55 | 4.38 | +.29 [.03, .51] → **partial** | +.62 |
| assembled MiSh-L | 4.42 | +.33 [.06, .57] → **real cost** | +.60 |
- **Vincent was half right:** medians cost every model ~.8–1.1 pp and inflated the saturating models' gap about 2× (.60 → .33). The rest is real.
- **The real part is shared by both new laws** (additive +.23, saturating +.29): it comes from leaving M1S-h's proportional noise (.45·a), not from saturation.
- **Where:** better in Nassar 2019 (−.7 to −1.1) and Fou1 (−.2); worse in Bruckner 1–3 (+.25 to +1.3, largest B2) and Loosen 1 (+.4); 2021, Loosen 2 ≈ 0.
- Knob distributions barely differ between models; the median artifact comes from coarse, lumpy grids (e.g., f: 330 people at .5, 251 at .3).

## What it means
- The rate-noise law is **not settled**. Likelihood favors additive/saturating (−2.9k, mostly Nassar 2019); group behavior favors M1S-h's proportional law
  in 6 of 7 scored sets (clearly in 4: Loosen 1, Bruckner 1–3; barely in 2021 and Loosen 2). A fit/behavior split like this points to a misspecified noise term, not a winner. D93's "saturating preferred on parsimony" holds
  only between additive and saturating; neither beats proportional on behavior.
- The matched-shared check missed this (shared a = .6 is where the laws coincide — flagged in D93).
- **Method change:** use own-knob population behavior as the standard population measure from now on (lower for every model; no median artifact).

## Next
Find which behavior features carry the Bruckner/Loosen cost (cheap diagnostic on these sims) before choosing the noise law for MiSh-L. Until then MiSh-L's
noise term is an open choice: proportional (behavior) vs saturating (fit, no jump exception).

Files: PREREG.md, run96.py, analyze96.py, chart96.py/png, sims96.json, summary96.json.
