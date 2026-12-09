# R111 — Sealed test of graded HARE (GD) on two fresh datasets (opened once, Dec 8 2026)

Pre-registered (PREREG.md, amended before opening). Code and data hashes verified at run time. Old (pre-R115) scoring; see R115 for the harmonized re-scoring.

## Pre-registered criteria — GD CONFIRMED on both datasets → GD ADOPTED as the HARE baseline
| | McGuire 2014 (32) | Vaghi 2017 (49: 25 HC + 24 OCD) |
|---|---|---|
| T1: GD vs Mish (bar −2n) | **−245** (bar −64), better for 18/32 → PASS | **−687** (bar −98), better for 45/49 → PASS |
| T2: GD vs fair Bayesian RBO-S | **−1,946** (28/32) → PASS | **−1,152** (35/49) → PASS |
| T3: behavior GD vs Mish | **4.46 vs 5.98**, CI [−2.01, −0.98] → PASS | **3.42 vs 5.08**, CI [−2.02, −1.28] → PASS |
| verdict | CONFIRMED | CONFIRMED |

## Reported comparisons (amendment; not criteria)
| GD minus … (negative = GD better) | McGuire | Vaghi | Vaghi HC | Vaghi OCD |
|---|---|---|---|---|
| **Nassar 2021 (N21)** | **+1,180** (GD better 14/32) | **+486** (GD better 26/49) | **−107** (15/25) | +593 (11/24) |
| M1S-h | −1,102 | −1,150 | −481 | −669 |
| textbook RBO | −17,875 | −20,912 | | |
| plain delta rule | −20,104 | −22,841 | | |
| told-HARE T1 (told noise) | +184 (T1 better) | **+844** (T1 better for 42/49) | +330 | +514 |

- The Nassar 2021 model still fits better overall on these two datasets, despite 3 more parameters. On Vaghi healthy controls, GD fits better.
- Both datasets were sealed whole (not split in halves); this deviation was stated in the prereg before opening. Both are now spent.
