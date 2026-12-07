# R104 — Sealed test of MiSh-L on Foucault exp 2 half B — FINAL (approved by Vincent Dec 7 2026; frozen before opening half B)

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
- **RBO** (textbook reduced Bayesian observer; R104a, validation gate passed; 4 knobs).
- **RBO-S** (RBO learning engine + MiSh-L's response stage; R104b, gate passed; 6 knobs) — the fair standard model. P2 applies to RBO, RBO-S and M1N.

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

## Pre-opening log
- R104a/b validation gates passed (development data). Half-A pipeline check (Dec 7; logged look #3 on half A; not confirmatory): script ran end to end;
  MiSh-L vs M1S-h −989 (11/15 better), vs M1N −3,987, RBO −48,970, RBO-S −5,541; behavior 1.63 vs 2.06 (CI −1.47..+.42). No code changed after it.
- Half-B integrity: all 15 folders match the ledger hashes (sha256 over sorted file bytes), verified before parsing. Script: r104/seal104.py (hash in FROZEN.txt).
