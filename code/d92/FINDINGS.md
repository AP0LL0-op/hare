# D92 — Within-person test: does full-jump spread follow the update noise law?

Cloud workspace, Dec 7 2026. PREREG before any D92 result. 8 development sets, 963 people, original M1S-h code. Foucault exp 2 not used.

## Result — pre-registered verdict: **jumps are separate**
| jump branch | ΔBIC vs M1S-h (fixed jump spread f·s) | better for |
|---|---|---|
| JU: spread grows .45·|d| (update law) | +26,728 | 15% |
| JE: spread grows .25·|d| (error law) | +15,576 | 21% |
| ME: error law in both branches (secondary) | +11,337 | 32% |
- A fixed jump spread beats both scaled laws by far more than the 1,926 bar, in 6 of 8 sets (JE gains slightly in B3 −22 and Foucault exp 1 −347).
- Behavior (secondary, ME): shared 8.72 vs 6.58, population 6.83 vs 4.93 → much worse.
- This replicates R32 (older model): full commits land with a fixed spread; they don't carry size-scaled noise.

## What it means
- The test can't pick between ζ and c via jumps, because **jumps don't carry the size-scaled noise at all**. It is not noise on the perceived error itself:
  a jump uses the same perceived error d̃ and lands precisely.
- So the jitter belongs to the **partial-update step**: computing a fraction of the error (u = a·d̃). Full jumps bypass that step (gain fixed at 1).
- Combined reading with D91 (interpretation, not tested): if the learning rate itself jitters additively on ordinary updates, u = (a + σ·ξ)·d̃, the update
  spread is σ·|d̃| — error-scaled, with σ = ζ ≈ .25 in rate units. That is the "learning-rate noise" structure in Nassar et al. 2016 and Bruckner et al.
  (their o1 is labeled learning-rate noise), and it explains all three facts: spread scales with the error across people (D91), the c–a link (D90/R90),
  and exact jumps (D92). The proportional form (u = a(1 + cξ)·d̃) explains the last but not the first two as well.
- Hardware reading: the noise sits in the unit that sets the update fraction (the rate/gain signal), not in the error representation or the motor output.

## Next
The additive learning-rate-noise form (ordinary spread = σ·|d̃|, jumps fixed) is exactly D91's ζ = .25 model. What it still needs is a pre-registered behavior check with matched
knobs (D91's check was confounded by the f median). If it holds, the circuit question becomes: what sets a rate signal's trial-to-trial SD at ≈ .25?

Files: d92_code.zip (PREREG.md, swap92.py, run92.py, analyze92.py, chart92.py, chart92.png, fits92.json, knobs92.json, sims92.json, summary92.json, FINDINGS.md).
