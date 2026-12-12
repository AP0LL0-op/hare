# M5o E2 freeze — written Dec 12 2026, BEFORE the FINAL-15 run

Held-out set: m5o-final15-definition.md (defined before any E2 dev). Code: agent27.py (`run_bank9`), lif2.c (`lif_cont`), e2_sweep.py, final_m5o.py.

## What E2 changes
Up to E1 the millisecond LIF inference circuit was re-created for every outcome. In E2 it runs continuously:
- Membranes, refractory counters, background conductances, synaptic traces and interneuron traces carry over from trial to trial.
- Each trial starts with a 200 ms gap with no outcome input, followed by the 200 ms outcome window.
- Only a recruited unit's population is re-initialized.

## Dev results (27 world types, 270 sessions; E1 = 18.186)
| Variant | Dev mean | Wins vs BOCPD |
|---|---|---|
| continuous, log-prior bias (exact), gap 0 | 18.168 | 19/27 |
| continuous, log-prior bias (exact), gap 200 | 18.138 | 20/27 |
| prior carried by ongoing activity only, gap 200, J_EE 0 | 19.478 | 5/27 |
| same, J_EE 3 | 19.441 | 5/27 |
| same, gap 50, J_EE 3 | 19.444 | 5/27 |
| same, gap 0 | 19.479 | 5/27 |
| **prior in intrinsic excitability, noisy (10%), 8-bit, gap 200** | **18.185** | 20/27 |
| same, half-speed excitability updates | 18.413 | 18/27 |
| same, harsh limits (30% noise, 6-bit) | 18.417 | 16/27 |

## Finding
On this circuit, the graded prior cannot be carried by ongoing activity alone. All four activity-only variants come in about +1.27 worse than E1, whatever the gap length or self-excitation. This is the same fine-tuning problem C2 ran into. The prior can be held as each population's intrinsic excitability: it is set locally from that population's own spike share on the previous trial and stored with E1's synaptic limits, and this costs nothing on dev.

## Frozen E2
`E2CFG = E1CFG + dict(cont=True, T_gap=200., prior="exc", exc_rate=1.)` (excitability uses E1's noise_p .1 and bits 8; range log 1e-4…0).

**Deviation from the pre-declared rule, stated openly.** The round-1 rule said that if every activity variant failed, the best continuous variant would be frozen. That would be "continuous, exact bias, gap 200" (18.138). I added round 2 (the excitability prior) and froze it instead, for two reasons. It is the biological version of the same mechanism, with the same limits as E1's synapses and no exact floating-point prior. And it differs from the rule's pick by only +0.047 on dev. All of this was decided on dev worlds only, before FINAL-15 was opened. The FINAL-15 definition's phrase "priors carried in ongoing activity" is therefore replaced by "priors in limited intrinsic excitability".

## Pre-declared reading for FINAL-15
On top = lowest mean among E2/BOCPD/RBO blind/delta AND at least 5/8 wins vs BOCPD. The main cost is E2 − E1 (target: CI includes 0). Also reported: E2 − D1, − B1.3, − rate bank. Side check: H1 people with E2.
