# Round 88 — Swap 2: perception noise (f) and hold threshold (θ) in adapted units

Cloud workspace, Dec 6 2026. PREREG (with the equation audit) before any R88 result. 8 development sets, 963 people. Original M1S-h code (shared 6.61; R80 6.60).

## Equation audit (the main result)
If a unit divides its input by an adapted gain g, adds fixed intrinsic noise f′, gates with a fixed threshold θ′, and rescales its output, then with g = s this is
**algebraically identical to M1S-h** (f′ = f, θ′ = θ). With g = the raw error trace σ̂ it is identical up to a per-person constant (√((2−a)/2)), i.e. a
reparameterization. So f and θ already are "fixed noise and a fixed gate, measured against the unit's adapted range." The empirical question is which trace
supplies the gain.

## Fitted variants
| | ΔBIC vs M1S-h | better for | shared (M1S-h 6.61) | population (M1S-h 4.89) | verdict (pre-registered rule) |
|---|---|---|---|---|---|
| AU: gain = raw gated trace σ̂ | +1,047 (within bar) | 46% | 7.53, CI +.48..+1.46 | 4.99, CI −.35..+.68 | fail (shared behavior) |
| UG: gain = ungated adaptation to all errors | +15,008 | 22% | 6.75, CI +.01..+.25 | 5.22, CI −.22..+.85 | fail |

- **AU:** the fit is equivalent (+1.1 per person; the difference is grid quantization), confirming the audit numerically. Behavior with population knobs is
  the same (n.s.). It fails on shared knobs because the 2021-control **medians land on different grid points** under the reparameterization: AU's shared set
  (a .525, θ′ .25, f′ .3) equals M1S-h knobs of about a .525, θ .29, f .35, versus M1S-h's shared .6 / .25 / .5. So the shared-knob comparison is between two
  different knob vectors, a grid/median artifact, not a mechanism difference. (Corrected before publishing: a first draft called this a units effect on knob
  transfer; with shared knobs every simulated person has the same a, so the conversion factor is the same for everyone.)
- **UG:** a plain, ungated adaptation to everything the unit sees fits much worse. **The gain must come from the gated trace** (errors admitted by the
  evidence-weighted gate, D87).

## What it means for the rewrite
- **Term 2 (f, θ) closed as grounded.** Error scale, perception noise and hold are one mechanism: one gated leaky error trace sets a unit's gain; the unit
  adds fixed intrinsic noise (f) and applies a fixed gate (θ) in those units. f = noise relative to dynamic range; θ = gate relative to dynamic range.
- The gain is not generic sensory variance adaptation (UG fails); it is the noise estimate that excludes errors judged to be changes.
- Keep knobs in s-units for continuity with earlier rounds (the √((2−a)/2) factor is a fixed per-unit constant, so this is local either way).

## Next
Swap 3: c (update variability ∝ |u|). Equation audit first: can a local noise source give SD ∝ |u| (constant CV), or only variance ∝ |u| (Poisson-like)?

Files: round88_code.zip (PREREG.md, swap88.py, run88.py, analyze88.py, chart88.py, chart88.png, fits88.json, knobs88.json, sims88.json, summary88.json, FINDINGS.md).
