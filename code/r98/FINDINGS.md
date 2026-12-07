# R98 — Rate-noise shape test (Dec 7 2026)

**Question.** Which rate-noise law fits people and keeps own-knob group behavior (the D96 standard)? D97 suggested noise proportional at low rates and
shrinking toward rate 1. PREREG.md written before runs. M1S-h base, 963 development people.

## Result (pre-registered)
| law | Σ ΔBIC vs M1S-h | share better | own-knob behavior vs M1S-h (CI) | gate |
|---|---|---|---|---|
| additive .25 (D91) | −2,888 | .55 | +.23 [.02, .39] | fail |
| saturating .55√(a(1−a)) (D93) | −2,864 | .50 | +.29 [.03, .51] | fail |
| capped min(.45a, .28) | −3,048 | .35 | +.10 [−.05, .22] | pass |
| **proportional × saturating .70·a√(1−a)** | **−4,741** | .56 | +.13 [−.11, .36] | pass |
| **per-person c (σ = c_i·a, 5 knobs)** | **−9,191** | .51 | **−.11 [−.32, .08]** | pass |
- **Adopted (pre-registered rule): per-person c.** Rate noise is a **trait**, like the learning rate: median c .35, mean .42, IQR .25–.6 (D90: wider than the
  recovery null; test–retest .46 in Loosen). Better in every set on fit (−250 to −2,517); behavior better in Nassar 2019 (−1.3), Fou1 (−.7), worse in B1/B2
  (+.3/+.5), not reliably different overall.
- **Best single-constant law: .70·a·√(1−a)** (proportional noise on a saturating signal): −4,741, beats additive/saturating by ~1.85k (just under the bar) and
  passes behavior. Vincent's "full chemical signal" survives in this form — scaled by rate — but per-person noise beats any one-constant shape by 4.4k.
- Grid choices: Q1 best at c = .70 (.60: −2,737; .80: −4,238); Q2 best at cap .28 (top of grid). Matched-shared behavior: all ≈ 6.6 (uninformative at a = .6).
- Rate split (cost sets): per-person c leaves slow learners about as M1S-h (wrong-way +.9 vs +.2) and improves fast learners (full −1.3 vs −2.6).

## What it means
- The ".45" we tried to derive isn't a universal constant; it's roughly the population mean of a per-person noise trait. The derivation question becomes:
  **what sets a person's c, and why is the population centered near .35–.45?** (D90 hints: people with more noise learn more slowly, ρ −.44.)
- The shape question is mostly absorbed by individual differences: once c varies by person, proportional noise is enough.
- MiSh-L update: rate noise = proportional with a per-person level (5th trait). Needs a re-assembly check with the Gaussian change detector.

Files: PREREG.md, swap98.py, run98.py, analyze98.py, chart98.py/png, fits98.json, sims98.json, summary98.json.
