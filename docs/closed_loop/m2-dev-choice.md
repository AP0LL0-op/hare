# M2 — dev rounds 6–7 and the version frozen for FINAL (written Dec 10 2026, BEFORE the FINAL run)

## Round 6: two-node HARE (agent11.run_hare2)
Old estimate + one candidate node (in the spirit of Wilson, Nassar & Gold 2013), with weights set by predictive likelihood vs a fresh change (H × uniform × q). Keeps HARE's learned noise (metaplastic), learned hazard and commit share q. All state is a few local scalars.
- Dev: 18.892, calm 10.210, beats BOCPD 17/27. Without q: 20.055 (q matters). Without meta: 18.946, 18/27.
- Faster after changes, worse in calm stretches. Loses on different worlds than the 1-node version.

## Round 7: two modules + local error-weighted mixing
P = w·P_1node + (1−w)·P_2node, w = e2/(e1+e2), where e1, e2 are each module's running |error| (rate .2). Local: each module only needs its own error.
- 1-node (round-5 best): 18.484, 16/27. 2-node: 18.892, 17/27. Plain average: 18.202, 19/27. Mix .2: 18.166, 19/27.
- Grid (7b) over 1-node floor start {.1,.03}, 2-node a {.1,.06,.03}, k {1,1.3}: means 18.157–18.464, wins 18–21/27 (BOCPD dev 19.278, calm 7.805).

## Frozen choice and why
Chosen: 1-node start a .1 (bg, meta mc 1, eta_max .1, adaptive floor eta .02) + 2-node a .1, k 1.3, mix rate .2. Dev 18.363, calm 8.046, 21/27 vs BOCPD.
Reason: every grid cell beats BOCPD's dev mean by ≥0.8, so the mean part of the FINAL criterion has margin; the win-count part (≥5/8 = 62.5%) is the tight one, so I picked the highest win count, then best mean.

## Honest caveats (before seeing FINAL)
- This is now a two-module learner. Each module and the mixer are local, but it is more machinery than HARE v2.
- Calm-stretch error is still slightly worse than BOCPD (8.05 vs 7.81).
- Rounds 6–7 were chosen after many dev looks; the FINAL set is the only clean test.
