# R105 — Second sealed test of Mish: Seow & Gillan 2020 (pre-registered Dec 7 2026, before opening half B)

## Data
Seow & Gillan 2020 (Sci Rep), OSF 2z6tw, SeowGillan_taskData.csv: 437 online adults, predictive-inference task of Vaghi et al. 2017 (different lab and task
design from development data: particle from circle centre, bucket on the edge, 0–360°, noise SD 12, two hazard conditions .025 / .125, 300 trials,
confidence rating each trial — not modelled). Split by person on arrival, before any behavioural look: seed 20261207, permutation of sorted unique ids,
218 = half A (exploration), **219 = half B sealed** (file SHA-256 in LEDGER_seow.json). Seen before split: README, column header, id column only.
Half A used for: σ check (12.0), loader, pipeline check.

## Models — frozen as in R104 (same code; hashes in R104 FROZEN.txt, plus seal105.py hashed in FROZEN.txt here)
Mish (MiSh-L, 5 knobs), M1S-h, M1N, textbook RBO, fair RBO-S. Loader: seal105.py (blocks = sequences; σ = 12; H per block from the file; ctx CP).

## Criteria (n = 219; bar = 2 BIC/person = 438)
- **P1:** Mish vs M1S-h summed ΔBIC < −438 AND Mish better for > 50% of people.
- **P2:** Mish beats M1N, RBO and RBO-S by ≥ 438 each.
- **P3:** own-knob group error (12 CP cells): Mish not reliably worse than M1S-h (bootstrap CI lower ≤ 0).
- **Verdict:** confirmed if P1 and P3 pass. No model changes in this round.
