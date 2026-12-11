# M4 freeze (written Dec 10 2026, BEFORE the FINAL-3 run)

Code: agent14.run_bank_local. Equivalence check (β 1, T 0 vs the M3 bank): max diff 0.0. Leak test passed.

## Dev grid (27 worlds; strong BOCPD 18.941 / calm 8.493)
| β | T | Mean | Calm | Wins | Winner ≠ min-weight unit |
|---|---|---|---|---|---|
| 1 | .3 | **17.777** | 7.757 | 24 | 26.7% |
| 1 | 0 (= M3 argmin) | 17.777 | 7.804 | 24 | 0% |
| .5 | 0 | 17.784 | 7.798 | 24 | 37.1% |
| .5 | .3 | 17.814 | 7.821 | 24 | 40.9% |
| .2 | 0 | 17.862 | 7.946 | 23 | 47.0% |
| 1 | 1 | 17.889 | 8.092 | 23 | 49.1% |
| .2 | .3 | 17.911 | 8.015 | 23 | 49.7% |
| .5 | 1 | 17.953 | 8.377 | 21 | 52.5% |
| .2 | 1 | 18.171 | 9.182 | 17 | 60.4% |

## Frozen choice
β = 1, T = .3: excitability = −log(own current weight), noisy winner-take-all through shared inhibition. It was the lowest dev mean outright (17.77686 vs 17.77718 for argmin), so locality costs nothing on dev. It picks a different unit than argmin on 26.7% of trials. Mostly these are near-ties among unused, near-zero-weight units, which is why the cost is negligible.

## Locality claim
Each unit uses only its own state, the input, and the broadcasts (noise level, hazard, change signal). Selecting which unit to recruit uses shared inhibition with neural noise. The readout is divisive normalization. No step reads all the weights to compute a minimum.
