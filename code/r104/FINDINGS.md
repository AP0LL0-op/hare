# R104 — Sealed test of Mish (MiSh-L) on Foucault exp 2 half B (Dec 7 2026)

Pre-registered and frozen before opening (claude/round104-prereg.md; code SHA-256 in FROZEN.txt, verified before the run). 15 untouched people, 1,470 trials
each, random-walk task (a different environment from development). Half-B files matched the ledger hashes 15/15 before parsing. Opened once.

## Pre-registered verdict: **CONFIRMED** (P1 and P3 pass; P2 pass)
- **P1 (fit vs M1S-h):** −1,057 summed BIC (bar −30); better for **10 of 15** people. Losses are small (≤ +15); wins up to −360.
- **P2 (vs every other model):** M1N −2,615; textbook reduced Bayesian −45,767; fair Bayesian (RBO-S: Bayesian engine + Mish's response stage) −4,875.
- **P3 (behavior, own fits):** group error 1.99 vs 1.87 for M1S-h (+.12, CI [−.53, +.95]) — not reliably worse (pass), but numerically slightly worse.
- Reported: median per-person noise c = .45 (development .35).

## What it means
- Mish's local form, built term by term on change-point tasks, fits new people in a different (drifting) environment better than its predecessor and than a
  matched Bayesian model. This is the project's first passed out-of-sample confirmation (R76's transfer test failed on knobs, not on fit).
- Limits: 15 people, one task family; behavior is equal, not better; fits are per person (no cross-task knob transfer tested here).
- The sealed half is now spent. Further confirmations need fresh data (data-ledger.md, fresh-data pipeline).

Files: PREREG.md, FROZEN.txt, seal104.py, rbo104.py, rbos104.py, run104a/b.py, results104a/b.json, seal104_A.json (pipeline check), seal104_B.json, chart104.py/png.
