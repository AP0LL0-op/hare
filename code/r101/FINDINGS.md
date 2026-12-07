# R101 — Is the learning rate derivable from a person's noise level? (Dec 7 2026)

Pre-registered (PREREG.md). MiSh-L with rate computed from noise, a = β0 + β1·c (4 knobs), 12 group links incl. the optimal-compensation slope −.27.
Run on Vincent's PC (54 s).

## Result — not derivable
- Every link loses: best (β0 .85, β1 −.50) **+18,381** vs MiSh-L with a free rate; **+9,307 vs M1S-h** (worse than the old model). Theory slope best
  (.75, −.27): +24,606. Worse in every set; better for only 35–37% of people.
- Behavior: own-knob group error 5.23 vs 4.00 (+1.23, CI [.80, 1.60]).
- Derived vs fitted rate: ρ .74 at best — the link exists, but rate carries much more than noise does.
- Caveat: the best link is at the grid edge (steeper/higher was improving by ~2–3k per step). The 18k gap and the behavior loss make a pass very unlikely, but a
  wider grid was not tested.

## What it means
- Learning rate stays a separate trait. The rate–noise link (R100 ρ −.38) is real but partial: noise explains a slice of why people differ in rate.
- MiSh-L keeps 5 traits. The "precision/engagement" hub (R100) is a correlation structure, not a single generator of the traits.

Files: PREREG.md, run101.py, results101.json (PC), analyze101.py, summary101.json, chart101.py/png; r101_pc.zip = PC package.
