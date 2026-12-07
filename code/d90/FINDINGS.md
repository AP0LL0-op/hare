# D90 — Can c (update jitter, .45) be derived? Screen of four routes

Cloud workspace, Dec 7 2026. PREREG (+ audit addendum) before any D90 result. 8 development sets, 963 people, original M1S-h code. Foucault exp 2 not used.

## Verdict
No route derives the **value** .45. Jitter is not optimal for the task (it always costs accuracy), it does not cause the 2× learning rate (it pushes the
best rate down, not up), and a count-of-events gain does not match the shape of people's updates. Two things did come out clearly:
c is a **stable personal trait**, and (exploratory) each person's **learning rate looks tuned to their own jitter**.

## Results by route
| route | test | pre-registered result |
|---|---|---|
| 1. c is a byproduct of another knob | free c per person; ρ with a, θ, f, lapse vs recovery null | **fail** by rule: strongest link c–a ρ = −.44 (null +.17; difference .61, but |ρ| < .5) |
| 2. .45 is optimal for the task | closed-loop accuracy across c | **fail**: c = 0 best in 8/8 sets; c = .45 costs 2.8–7.5% accuracy |
| 3. jitter explains the 2× rate | accuracy-optimal a across c | **fail**: optimal a falls with c (−.09 from c = 0 to .45), as the equation audit predicted |
| 4. count-based ("chemical pulse") gain | gamma vs Gaussian gain, update-ratio shape | **fail**: Gaussian closer in 8/8 sets (diff CI +.26..+.41) |

## What T1 showed about c itself
- Freeing c per person improves fit: ΔBIC −9,191 (5 knobs vs 4), better for 51%.
- Real spread of c (.15 to 1.0; 106 people at .15, 32 at 1.0) is much wider than the recovery null (true .45 → 148/160 fitted at .35–.45): **people genuinely differ in c**.
- Test–retest in Loosen (219 people, weeks apart): **ρ = .46**, similar to the learning rate (.48–.56) → a trait, not noise in the fit.
- Dataset medians .35–.6 (Foucault exp 1 highest, .6).

## Exploratory (post hoc): the rate is tuned to the jitter
- Within datasets, people with higher c use a lower a: slope −.36 per unit c (mean over sets). The accuracy-optimal a in simulation falls with c at −.27.
  Across the 8 sets, the two slopes correlate **r = .75**. The recovery null shows the opposite sign (+.17), so this is not a fitting trade-off.
- Reading: people seem to compensate for their own update noise by learning more cautiously, roughly as much as optimal compensation predicts. That would make
  **a partly derivable from c** (and the environment), not c from a. c behaves like an input to the system, a primitive like a Weber fraction.
- Caveats: post hoc; optimal a computed with population knobs on a coarse 5-point grid; needs a pre-registered per-person test.

## Other exploratory observations
- People's updates at mid surprises are **more tightly peaked** than either model predicts (ratio .5–1.0: people 48%, models ~35%; ratio > 1.25: people 3.7%,
  models ~7%). The constant-CV Gaussian is a coarse summary; part of .45 may be absorbing a mixture of update modes. Fits the research report's suggestion to
  refit with Bruckner's linear noise form + a perseveration mixture.
- Energy/precision context (not a derivation): c = .45 costs ~3–7% accuracy vs perfect precision; going to .3 would buy ~1.5–4%. Under 1/√N noise, halving c
  needs ~4× the events. So the brain is paying a small accuracy price for jitter; an energy trade-off could explain that, but needs an energy price to test.

## Literature checked during the round
- Findling & Wyart 2024 (Sci Adv), verified: human Weber fraction ζ (noise SD = ζ·|PE|) median 0.25 [0.19, 0.34] (lab), 0.37 [0.21, 0.52] (online); RNNs 0.20.
- LC phasic burst spike counts: no source found giving a natural count per update; the "≈5 events" idea stays speculative (and T4 argues against a gamma-shaped gain).

## Most promising next steps
1. **Pre-registered test of rate-tuned-to-jitter** (per person: does each person's fitted a sit near the accuracy-optimal a for their own c and environment?).
   If yes, M1S-h loses a free knob (a derived from c), and c is established as the primitive.
2. **Is .45 partly a modeling artifact?** Refit with a linear (Bruckner-style) noise form and/or a two-mode update distribution; see how far c drops and whether
   the mid-surprise peak is captured.
3. Energy route needs outside data (arousal/pupil or neural); park.

Files: d90_code.zip (PREREG.md, t1.py, t2.py, t4.py, a1.py, a2.py, chart90.py, chart90.png, t1.json, t2.json, t4.json, a1.json, a2.json, FINDINGS.md).

## Update (after R90 and D91, same night)
The exploratory "rate tuned to jitter" reading has a simpler competitor: if update noise scales with the perceived **error** (SD = ζ·|d̃|), then measured
relative to the update it is ζ/a, so c falls as a rises automatically. ζ = c·a is far more constant than c (median .245; dataset medians .20–.28), and D91
found ζ = .25 fits better than c = .45 (−2,888 BIC), matching Findling & Wyart's independent human value. Both readings fit the same pattern; D91's
within-person jump-spread test is the proposed tie-breaker. See d91-findings.md.
