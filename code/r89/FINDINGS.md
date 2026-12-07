# Round 89 — Swap 3: update variability c

Cloud workspace, Dec 6 2026. PREREG (with equation audit) before any R89 result. 8 development sets, 963 people. Original M1S-h code (shared 6.61).

## Equation audit
If the update gain varies trial to trial, u = a(1 + c·ξ)·d̃, the spread given d̃ is c·|u| — **identical to M1S-h**. So M1S-h's c is multiplicative gain noise
(constant coefficient of variation; Weber-scaled computation noise in the literature). The alternative local form, spike-count-like noise, gives spread ∝ √|u|.

## Result — PF fails; constant CV preferred
| | ΔBIC vs M1S-h | better for | shared (M1S-h 6.61) | population (M1S-h 4.85) |
|---|---|---|---|---|
| **PF** spread² = κ·s·|u|, κ = c² (matched at |u| = s) | **+17,749** | 27% | 7.64, CI +.55..+1.59 | 5.97, CI +.60..+1.61 |
| PF, κ = c²/2 (sensitivity) | +21,633 | 29% | — | — |
| PF, κ = 2c² (sensitivity) | +27,976 | 14% | — | — |
- Worse in every set (2021 +1,967 … Loosen 1 +5,085). Not a tuning issue: every κ loses.

## What it means
- **Term 3's form is grounded:** people's update spread grows in proportion to the update — what multiplicative noise on the update gain produces (e.g.
  trial-to-trial variability of synaptic efficacy that scales the whole update), not spike-count noise.
- **The value c = .45 is still borrowed.** R68/R80 showed it can't be removed (c = 0 fails badly); this round shows its form, not where .45 comes from.
  Under the gain-noise reading, c is the gain's trial-to-trial CV — measurable in principle, not from these tasks.

## Hardware spec (terms 1–3)
One gated leaky error trace sets each unit's gain; fixed intrinsic noise (f) and a fixed gate (θ) in its units; a Gaussian change detector; the update gain
jitters multiplicatively with CV c.

Next: Swap 4 (change detection + reset as a broadcast event + context shift), then the lockbox test once LEDGER.json is available.

Files: round89_code.zip (PREREG.md, swap89.py, run89.py, analyze89.py, chart89.py, chart89.png, fits89.json, knobs89.json, sims89.json, summary89.json, FINDINGS.md).
