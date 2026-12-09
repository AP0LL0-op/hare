# R126 — HARE vs noise-aware and noise-blind comparison models, all data (exploratory audit, Dec 8 2026)

All 1,685 people (dev 1,400 + Wall 101 + Simoens 103 + McGuire 32 + Vaghi 49), harmonized scoring. Exploratory audit on already-opened data; no sealed claim.

| comparison (negative = left better) | Σ |
|---|---|
| HARE (blind) − N21 (told noise) | **−14,014** |
| HARE (blind) − N21 (blind) | **−20,824** |
| HARE (blind) − RBO-S (told) | **−30,649** |
| HARE (blind) − RBO-S (blind) | **−25,418** |
| HARE told − N21 told | **−27,938** |
| cost of learning the noise for HARE (GD − T1) | +13,924 |

N21 still beats blind HARE on Nassar 2019 (+896), McGuire (+1,279), Vaghi (+464), Bruckner b2 (+283) and Simoens (+191). HARE wins on the other datasets.
