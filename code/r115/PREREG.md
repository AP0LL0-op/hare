# R115 — Scoring harmonization: exact zeros as discrete outcomes in every model (pre-registered Dec 8 2026, before any R115 result)

## Why
D115 found that holds are exact-zero moves (20–56% of trials) and that the models scored them with different arbitrary widths:
- HARE family, RBO family and the delta rule used N(y; 0, z0), with z0 = 1.5 on 0–300 screens and 1 elsewhere;
- Nassar 2021 (N21) used N(y; 0, 1).

That alone inflated N21's development lead by about 21.7k on four datasets. Model comparisons are only valid if identical outcomes are scored identically.

## Change (the same for every model; nothing else changes)
- **An exact-zero move is scored by its probability P(y = 0):**
  - HARE family: lapse + (1 − lapse)(1 − D)·P(hold);
  - RBO-S: lapse + (1 − lapse)·P(hold);
  - RBO and delta rule: lapse;
  - N21: (1 − 5% uniform)·P(no-update).
- **A non-zero move** is scored with the model's density for that move, with the zero component removed.
- All models then share one reference measure (point mass at 0 + Lebesgue elsewhere), so likelihoods and BICs are comparable.
- z0 keeps its other role, as the floor of HARE's update-noise spread.
- **Models:** GD (R110), told-HARE T1 (R113), Mish (R99), M1S-h (R80), RBO-S (R104b), RBO (R104a), delta rule, N21 (R112 port). Same knobs and grids/optimizer as before.
- **Decision (made now, before results):** from R115 on, all model comparisons use this discrete-zero scoring.

## Data
- 1,400 development people (main).
- McGuire 2014 + Vaghi 2017, already opened in R111. Exploratory re-scoring only; no confirmatory claims.

## Predictions (stated before running; reported pass/fail; dev data)
- **P1:** GD is ahead of N21 on all development data (summed ΔBIC < 0).
- **P2:** on Bruckner 1–3 + Nassar controls (the z0 = 1.5 sets), N21's former +20,285 lead is gone (ΔBIC ≤ 0).
- **P3:** N21 is still ahead on the Nassar 2019 cannon set.
- **P4:** GD still beats Mish.
- **P5:** GD still beats RBO-S on both the development and Seow parts.

## Reported
ΔBIC of GD vs every model, and T1 − N21, by part and by dataset. Sealed sets: by dataset and Vaghi group (exploratory).
