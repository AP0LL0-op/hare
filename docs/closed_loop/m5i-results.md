# M5i — B3.1 dev sweep result (Dec 11 2026): no shape fix closes the learned-synapse gap → stop rule triggered, FINAL-10 NOT run

Proposal: m5i-b31-proposal.md. Stop rule written there before the sweep: "If nothing closes ≥ half of the +0.19, recommend D0 (B2.1's parametric bump) and move to B4." On dev the B3 − B2.1 gap is 0.382, so half means a dev mean ≤ 18.003.
Code: agent21.py (H, W, Dd mechanisms, input-map neighbourhood, bus output), b31_sweep.py (one-command sweep with a pre-declared narrow rule; portable package hare_b31.tar.gz). Output: b31_sweep.json, b2/b31_sweep_cloud.log. 18 configurations on the 27 dev worlds; the B2.1 and B3 references reproduce exactly (17.812, 18.194).

| Variant | Dev mean | Calm | Wins vs BOCPD |
|---|---|---|---|
| ref B2.1 (set synapses) | 17.812 | 7.290 | 24/27 |
| best B3.1: dendritic settling D .5, kd 2.5 | 18.182 | 8.185 | 17/27 |
| D .5 kd 2 / D .25 / D .75 | 18.183 / 18.183 / 18.191 | 8.35 / 8.19 / 8.58 | 17 / 18 / 18 |
| ref B3 (no fix) | 18.194 | 8.009 | 19/27 |
| H (heterosynaptic surround) r2 / r3 / strength 3 | 18.214 / 18.249 / 18.747 | 8.28 / 8.35 / 9.68 | 18 / 15 / 12 |
| W (weight-dependent) cap 1.5 / cap 1.2 ×2 | 18.315 / 18.643 | **7.86 / 7.83** | 18 / 16 |
| combos (H+W, D+H, D+W) | 18.24–18.34 | 8.2–8.6 | 16–17 |
| D1 kd1 (strong local settling) | 18.512 | 9.681 | 13/27 |

## Verdict
- Best B3.1 = 18.182, only 0.012 better than B3 (noise). It closes 3% of the gap, far from the 50% needed. **Stop rule → no freeze, FINAL-10 not run** (it stays unused and goes to B4).

## The diagnosis was partly wrong (useful)
- Mechanisms that sharpen the field toward one peak (H, D) made calm error WORSE (up to 9.7). The one mechanism that flattens peaks (W, BTSP-like caps) made calm error BETTER (7.86 vs B3 8.01), though its change response got worse.
- So B3's calm cost is mostly over-peaked (overconfident) learned fields, not multiple lumps. When a few recent outcomes land close together, the learned field becomes narrower than the true noise. Every outcome then looks more surprising than it should, and belief hops between units.
- B2.1's set bump takes its width from the shared, prior-shrunk noise estimate (ν0 = 10 pseudo-counts), so it can't become over-narrow. That shrinkage toward the shared noise is what the learned synapses lack. Round 32's "default profile" mix did not supply it either.

## Recommendation (per the stop rule)
- Adopt **D0**: keep B2.1's smooth tuning field. Its centre and width come from local traces (the unit's own running mean, plus spread shrunk toward the shared noise). That reads as a BTSP-like field set by local signals; the assumption is stated, not hidden.
- Move to **B4** (noise/hazard learners as a separate noradrenaline-like organ on the bus). FINAL-10 is reserved for it.
- If learned synapses are revisited later, the lead is a width floor tied to the shared noise (a synaptic analogue of ν0 shrinkage), e.g. W-style caps whose cap tracks S. Not tested.
