# M2 plan — multi-round push to get agent-mode HARE on top (written Dec 10 2026, before any M2 run)

Vincent (Dec 10): "research this and test until it comes out on top this time. That may mean multiple rounds." He is away; working unattended.

## Reading of the goal (stated up front)
"On top" = agent-mode HARE has the lowest mean MAE of all NON-oracle learners (BOCPD learning Bayesian, RBO blind, delta) on a FINAL held-out set, AND beats BOCPD in at least 5 of the 8 final worlds. The told observer is the ceiling, not a competitor.

## Guard against "test until it wins" (forking paths)
- All iteration happens on development worlds only (the 17 DEV types, plus every previously used test world, now considered seen).
- BOCPD gets the same treatment: its global hazard and prior are re-tuned on the same development data each round.
- The FINAL set below is defined now, never used for selection, and run exactly ONCE at the end with whichever version is chosen on development data. Whatever it shows is reported.

## FINAL held-out set (seeds 900000+, 60 sessions × 400 trials each)
- Z1: σ 15, h .05
- Z2: σ 35, h .1
- Z3: σ switches 7 ↔ 28 every 100 trials, h .06
- Z4: regime blocks of 90 (clean h .1 vs h .02 + 20% outliers), σ 25
- Z5: drift (SD 2) + jumps h .03, σ 12
- Z6: σ 45, h .03
- Z7: Student-t (df 3) noise, scale 15, h .08
- Z8: σ ramps 30 → 8, h .05

## Round structure
Each round: (1) a written hypothesis from the diagnosis/literature, (2) candidates, (3) development scoring with a fixed tuning grid, (4) keep if development mean improves and calm-stretch error improves. Main known problem: the false-alarm loop (noise underestimated → false alarms → inflated hazard), which makes HARE unsettled in calm stretches.
