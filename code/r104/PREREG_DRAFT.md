# R104 — Sealed test of MiSh-L on Foucault exp 2 half B — DRAFT for Vincent's review (Dec 7 2026). Not final until approved; no exp 2 data loaded.

## Data
Foucault, Weber & Hunt (eLife 2026) exp 2 (random-walk environment: mean drifts, no change points; noise SD 10/30 switching), **half B: 15 people**, sealed
since Dec 6 (LEDGER.json, seed 20261206). Re-download the repo; **verify every half-B file against the ledger hashes before parsing**; abort on mismatch.
Loader: r76/foucault2_load.py (unchanged). Half A (15, opened in R76) may be used beforehand only as a pipeline check (logged as a look).
Note: development tasks were change-point tasks; this is a different environment (R76: mechanism held, knob transfer from exp 1 failed).

## Frozen models (code SHA-256 in FROZEN.txt; no changes after approval)
- **MiSh-L** (R99): Gaussian change detector + evidence-weighted scale gate, η .015, learned q, all-or-none reset, f/θ in adapted units, proportional rate
  noise with per-person c; 5 knobs (a, θ, f, lapse, c).
- **M1S-h** (R80; 4 knobs) — the model MiSh-L replaces.
- **M1N** (R62; 4 knobs) — the older baseline used in R76.
- **[Decision needed] a standard textbook model:** reduced Bayesian observer (Nassar et al. 2010) with fitted hazard, noise scaling and update noise.
  Not in our codebase: needs a build + validation round on development data (and the half-A pipeline check) before the seal is opened.

## Pre-registered criteria (15 people; bar = 2 BIC/person = 30)
- **P1 (fit):** MiSh-L vs M1S-h: summed ΔBIC < −30 AND MiSh-L better for ≥ 8 of 15 people.
- **P2 (fit):** MiSh-L beats every other model (M1N; standard model if included) by ≥ 30 summed.
- **P3 (behavior, own fits):** own-knob group error (12 CP cells, one-step sims, 20 reps, fixed seeds): MiSh-L not reliably worse than M1S-h
  (bootstrap 95% CI of the difference includes or is below 0).
- **Verdict:** MiSh-L **confirmed** if P1 and P3 pass. P2 reported as pass/fail. Failures reported plainly; no model changes in this round.

## Reported, not criteria
Transfer behavior with Foucault exp 1 knob medians (R76's failed test, for comparison); per-person c distribution vs development (median .35);
shared-knob behavior; per-person ΔBIC list.

## Procedure
1. Vincent approves this draft (and the standard-model decision). 2. If included, build + validate the standard model on development data. 3. Pipeline check
on half A. 4. Freeze: write FROZEN.txt (hashes) + final PREREG. 5. Download, verify hashes, open half B once: report P1–P3 first, log in data-ledger.md,
then the full report.
