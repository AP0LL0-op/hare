# D97 — Which behaviors carry the non-proportional noise cost? (descriptive, Dec 7 2026)

Data: D96 own-knob sims; no new fits. Behavior profile = context × error size (small/mid/big) × response type (hold, wrong-way, partial 0–.8, full >.8).
Descriptive only (PREREG.md): no pass/fail; mechanisms below are hypotheses.

## Where the cost lives (MiSh-L vs M1S-h, change in |model − people|, pp summed over cells)
- **Cost sets (Bruckner 1–3, Loosen 1):** partial +19.0, full +13.8, wrong-way +6.6, hold +0.1; small +12.1, mid +27.5, **big −0.1**.
  MiSh-L predicts fewer partial moves, more >.8 moves and more wrong-way moves on small/mid errors than people make. Big errors are unaffected.
- **Nassar 2019 (gain set):** the reverse — partial −12.3, full −16.4, mostly on big errors (−15.6).
- Additive noise shows the same pattern at about 60% of the size → it's about leaving proportional noise, not saturation.

## By people's fitted rate (cost sets, small+mid errors, model − people)
| | wrong-way | partial | full |
|---|---|---|---|
| low a ≤ .45 (n 184): M1S-h → MiSh-L | −0.2 → **+2.5** | −7.7 → **−9.6** | +4.7 → +4.7 |
| mid a .6–.7 (n 303) | −0.1 → +0.1 | −4.6 → −5.1 | +3.2 → +3.3 |
| high a ≥ .8 (n 156) | +0.2 → +0.6 | +2.8 → **−0.8** | −5.6 → **−2.3** |
- **Slow learners:** the new law gives them too much jitter (σ ≈ .27 at a = .45 vs .20 proportional) → updates spill below 0 and past .8. Proportional is right here.
- **Fast learners:** the new law helps (σ .22 vs .36 at a = .8) → saturation is right here.
- Free-c fits agree (D90): σ = c·a ≈ .20 in Bruckner sets (low a), ≈ .25–.28 elsewhere; per-person σ rises with a to ~.27 by a = .6, then roughly flat.
- Caveat: a is fitted per model (confounded split); descriptive.

## What it means
- People's rate noise looks **proportional at low rates and shrinking toward rate 1** — neither law alone. One-constant candidates:
  σ = c·a·√(1−a) (proportional gain noise on a saturating signal), or proportional with a cap. Alternative: noise as a per-person trait (free c: −9.2k BIC, D90).
- **Correction to D93:** after R94 the reset is a separate all-or-none event that bypasses the rate step, so no noise law needs a "jump exception".
  The parsimony argument for saturation is gone; it has to win on data.
- Pre-existing gap: every model under-predicts partial moves on small/mid errors in Bruckner sets by 5–9 pp (M1S-h included). Separate issue, noted.

Files: PREREG.md, diag97.py, diag97.json, chart97.py/png.
