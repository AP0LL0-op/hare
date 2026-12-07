# D86 — Do people tolerate big errors more while their noise estimate rests on little evidence?

Cloud workspace, Dec 6 2026. PREREG before computing. 8 development sets (963 people; Foucault exp 2 not used). M1S-h = own R84 fits; NT = same noise estimator
with a Gaussian surprise test (refit this round).

## Pre-registered result — inconclusive
Full-jump rate on big errors (z ≥ 2, CP), first 30 trials of the session minus later:
| | mean over sets |
|---|---|
| people | −.024 (CI −.053..+.008) |
| M1S-h (t test) | −.061 |
| Gaussian test (NT) | −.030 |
- G (positive = M1S-h closer to people) = −.008, CI −.019..+.009 → **inconclusive**. Sets split: M1S-h closer in 2019, Loosen 1, B2; NT closer in 2021, Loosen 2, B3.
- Both models predict fewer early jumps; M1S-h predicts more of a drop than people show. Early trials also mix task learning (caveat stated in the PREREG).
- Secondary (noise switches within a block): only Foucault exp 1 has them in this layout (Bruckner 1 switches between blocks). People −.038; both models −.026.

## Exploratory (post hoc): where the t test's fit gain sits
Per-trial log-lik difference (M1S-h − NT) at each person's best knobs; total gain 3,070 log-lik (≈ −6,141 BIC, matching R84).
| | errors z < 2 | 2–4 | ≥ 4 | share of trials |
|---|---|---|---|---|
| first 30 trials | 21.7% | 6.0% | 2.6% | 11% |
| trials 31–100 | 21.6% | −2.2% | 0.4% | 26% |
| trial 101+ | 42.5% | 12.1% | −4.6% | 63% |
- **Front-loaded:** 30% of the gain sits in the first 11% of trials (~2.7× per trial), as evidence-weighting predicts.
- **But it sits on small errors** (86% of the gain on z < 2, which are 75% of trials), not on big-error jump decisions.
- Likely reading (not tested): the surprise test also decides which errors feed the scale estimate (weight 1 − r). A Gaussian test flags more moderate errors
  as changes, drops them from the scale, and so changes how small errors are held and moved. The t test's value would then be "keep moderate errors in the
  scale," which fits D78 (people judge errors against their total error scale).

## What it means
- The direct behavioral signature I proposed (fewer early full jumps) does not separate the models in these data.
- The t test's advantage is real and strongest early in a session, consistent with evidence-weighting, but it works through the scale/small-move behavior.
- The "tails narrow with evidence" assumption stays plausible and open. A cleaner test needs data where the noise level is unknown and changes within a
  block, with enough big errors early.

Files: d86_code.zip (PREREG.md, check86.py, analyze86.py, where86.py, chart86.py, chart86.png, raw86.json, d86.json, where86.json, FINDINGS.md).
