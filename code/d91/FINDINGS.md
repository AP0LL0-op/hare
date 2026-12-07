# D91 — Is the update noise scaled to the error (ζ) or to the update (c)?

Cloud workspace, Dec 7 2026. PREREG before any D91 result. 8 development sets, 963 people, original M1S-h code. Foucault exp 2 not used.

## Result — pre-registered verdict: not separated (fit favors error-scaled; behavior check fails)
| | ΔBIC vs M1S-h (c = .45) | better for |
|---|---|---|
| ζ = .20 | −904 | 49% |
| **ζ = .25** (best on grid; = Findling & Wyart's human value) | **−2,888** | **55%** (better in 7/8 sets; 2021 +154) |
| ζ = .30 | +175 | 51% |
| ζ = .35 | +6,532 | 42% |
- Fit criterion for "error-scaled" met (≤ −1,926).
- Behavior criterion not met: shared 6.63 → 7.21 (CI +.26..+.71); population 4.88 → 5.13 (CI +.07..+.46). Foucault exp 1 population better (5.86 → 4.39).

## Exploratory (post hoc): most of the shared-behavior loss is a grid-median artifact
Under ζ = .25 the 2021-control median of f landed on .3 instead of .5 (all other shared knobs identical). Re-simulating ζ = .25 with M1S-h's shared knobs:
6.72 vs 6.63 (CI +.05..+.13). So ~85% of the 0.58 gap was the knob median; a small real cost (~0.1) remains. Losses sit in small/mid-surprise partial and
wrong-way moves.

## What it means
- **The best error-scaled constant is ζ = .25, the same value Findling & Wyart (2024) fitted in a different task (reward learning; lab median .25).**
  Two independent paradigms land on the same number. That's the strongest hint so far that ζ, not c, is the more basic constant.
- Caveat on independence: within a person, ζ|d̃| and c|u| differ only by the person's fixed rate a, so D91 is a between-person test of the D90/R90 pattern
  (relative jitter falls as rate rises), now pre-registered and quantified — not a new, independent line of evidence.
- Not adopted. The fit gain is real but modest (−3 BIC per person); behavior is a wash after the artifact, slightly worse.

## Decisive next test (within person)
In M1S-h, full jumps land with spread f·s (fixed in noise units). If update noise is truly error-scaled, jump spread should also grow with |d| (≈ .25·|d|),
inside the same person. Compare jump-branch spread ∝ |d| vs constant, per person. That separates the two forms without relying on differences between people.

Files: d91_code.zip (PREREG.md, swap91.py, run91.py, analyze91.py, expl91.py, fits91.json, knobs91.json, sims91.json, summary91.json, FINDINGS.md).
