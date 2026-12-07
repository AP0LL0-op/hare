# Round 84 — Swap 1: a local spread rule for the error scale

Cloud workspace, Dec 6 2026. PREREG before any full result (smoke check on 3 people disclosed). Amendment before opening any output: the original M1S-h code
arrived mid-round (claude/code/m1sh-core.md), so the primary analysis uses it; the rebuilt-code run is a robustness check. Data: 8 development sets, 963 people.
**Foucault exp 2 not used** (half-A IDs unavailable; the exp 2 folder was deleted from the local clone so half B could not be touched).

## Baseline check
Original M1S-h code reproduces R80: shared 6.59 (published 6.60), shared knobs a .6 / θ .25 / f .5 / lapse .075 (= knobs80 B0).

## Result — Swap 1 FAIL (both variants)
| | ΔBIC vs M1S-h | better for | shared behavior (M1S-h 6.59) | population (M1S-h 4.92) | verdict |
|---|---|---|---|---|---|
| **L1** local log-domain rule, count step | **+5,643** (+5.9/person; bar ≤ +2) | 51% | 6.87, CI +.11..+.48 (worse) | 4.70, CI −.59..+.19 | **fail** |
| L0 local rule, fixed step η | +14,121 | 40% | 7.25, CI +.37..+1.05 | 6.13, CI +.72..+1.73 | fail |
- By set (L1): worse everywhere except 2019 (−391); largest losses B1 +1,888, B3 +1,310, Loosen 1 +1,186.
- Robustness (rebuilt code, opened after the primary verdict): same verdict — L1 +7,239, shared 6.84; L0 +16,325, shared 7.25.

## Exploratory (post hoc): where the loss comes from
| variant | estimator | surprise test | ΔBIC vs M1S-h |
|---|---|---|---|
| L1 | local log-domain spread rule | Gaussian | +5,643 |
| L2 | plain running mean of d² (count step) | Gaussian | +6,266 |
| NT | **M1S-h's own estimator** (same leaky sums) | Gaussian | +6,141 |
- All three lose about the same. **The estimator form doesn't matter; the loss is the surprise test.** M1S-h judges surprise with a Student-t whose tail width
  depends on how much evidence the scale rests on (dof = the leaky weight sum B). Replacing it with a Gaussian costs ~6k BIC whatever the estimator.

## What it means
- The Möller-style single-variable rule is a valid local estimator of the scale, but swapping it in costs fit because it drops the uncertainty-aware surprise test.
- Re-reading M1S-h's noise layer with the R83 locality test: it is two leaky traces (Σw·d² and Σw), their ratio, and a surprise test whose tail width is set
  by the weight trace. Each piece is something a neuron could plausibly hold (decaying traces; divisive normalization; a count-dependent gain). On that reading
  **term 1 already passes the locality test as written**; what people show is that surprise is judged with confidence in one's own scale (heavy tails early or
  after forgetting). This is an interpretation, not a tested swap.
- Exploratory: the local rules' scale sits closer to the true σ (L1 0.95–1.16 vs M1S-h 0.99–1.25, 2019 excepted), but NT keeps M1S-h's scale and still loses,
  so the scale level is not the cause.

## Next options
1. Treat term 1 as grounded (leaky traces + evidence-weighted t test) and move to Swap 2 (f and θ in adapted units; equation audit first).
2. Or test it formally: a pre-registered local form of the t test (e.g., dof from a decaying count trace with its own time constant), to show the uncertainty
   weighting itself has a local implementation.

Files: round84_code.zip (PREREG.md, swap84.py, run84b.py, analyze84b.py, expl84.py, chart84.py, chart84.png, fits84b.json, knobs84b.json, sims84b.json,
summary84b.json, expl84.json; robustness: m1sh.py, data84.py, run84.py, analyze84.py, fits84.json, sims84.json, knobs84.json; FINDINGS.md).
Original-code modules used: r62/noiseN.py, r72/circ72.py (trimmed), r73/small73.py (trimmed), r80/pass80.py (B0 path verbatim).
