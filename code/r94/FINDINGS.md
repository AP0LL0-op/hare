# R94 — Swap 4: change detection as a graded broadcast vs a coin flip (Dec 7 2026)

**Question.** M1S-h resets with a coin flip: jump fully with probability q·r (r = change belief from the surprise test, q = learned jump trust), else update
at rate a. Can this be one graded broadcast signal (alarm strength q·r; rate a + (1−a)·q·r) that every synapse hears? Crossed with D93's two rate-noise laws,
because a graded rate varies within a person and would give the within-person test of saturating noise.

**Paper check first (audit_q.py, no fitting).** q ≈ .66 when r ≥ .9 (people jump only ~2/3 of the time even when the model is sure); q varies across people
(.32–.95) and tasks (≈ .43 Nassar 2019/2021, ≈ .7 others) but barely within a person (SD ≈ .07) → slow level, kept. The coin flip's mean rate equals the graded
rate exactly; the models differ only in update shape on uncertain trials (alarm .1–.9 on ~15% of trials). Context shift reduces to graded (linear readout) → not fit.

## Result (pre-registered; PREREG.md)
| model | Σ ΔBIC vs M1S-h | shared behavior vs M1S-h (CI) |
|---|---|---|
| coin flip, additive (= D91 E) | −2,888 | +.10 [.03, .16] |
| coin flip, saturating (= D93 B55) | −2,864 | +.02 [−.05, .06] |
| graded, additive | +8,740 | +1.43 [1.17, 1.73] |
| graded, saturating | +4,286 | +.72 [.51, 1.01] |
Sanity: coin-flip models reproduce D91/D93 exactly.

1. **Shape: coin flip supported.** Graded worse by 11,628 (additive) and 7,149 (saturating); 27–31% of people prefer it. Loses big in Nassar 2019,
   Loosen 1–2 (+2–5k each); small wins in Bruckner 2–3 and Foucault 1 (−100 to −1,000). By trial: graded gains on low-alarm trials (+2.4k log-lik) and loses on
   alarm .1–.5 (−1.4 to −2.1k) and ≥ .5 (−4.6 to −6.1k) → on surprise trials people either jump or make a normal partial update, not something in between.
2. **Noise law (within person): not interpretable**, as pre-registered. Inside the graded model saturating beats additive by 4,455 (67%), but that model is rejected.
   Inside the coin flip the laws stay tied (+24). Secondary bins: saturating fits low/mid-alarm trials better and high-alarm trials worse in both shapes.
3. **Behavior:** the best model by BIC (coin flip additive, 24 ahead of saturating) is slightly but reliably worse than M1S-h (+.10) → criterion 3 fails by the
   letter; the BIC-tied saturating coin flip passes (+.02, CI includes 0). Both graded models fail clearly.

## What it means
- **Term 4's form is grounded as an all-or-none broadcast event:** each trial a global "change" event either fires (full reset, rate 1) or doesn't, with
  probability q·r. That is M1S-h's current form, so the swap confirms it rather than replacing it. It fits the idea of noradrenaline bursts as a network reset
  (Bouret & Sara 2005) better than a graded learning-rate signal.
- **Open in term 4:** q, a slow per-person "trust the alarm" level (learned from whether past jumps paid off). Candidate: a slow global integrator, like lapse.
- **Saturating vs additive rate noise stays a tie on data.** The graded-rate route to a within-person test is closed because people don't use graded rates.
  Saturating remains preferred on parsimony and mechanism (D93); its matched-knob behavior is the only one of the four that equals M1S-h.

## Status of the rewrite
Term 1 grounded (D87); term 2 grounded (R88); term 3 form grounded (R89), law saturating by parsimony (D93), constant κ fitted; term 4 form grounded (R94),
q open; lapse = global state. Borrowed/fitted constants left: κ (.55), η (.015), q's learning.

Files: PREREG.md, audit_q.py/json (paper check), swap94.py, run94.py, analyze94.py, chart94.py/png, fits94.json, knobs94.json, sims94.json, summary94.json.
