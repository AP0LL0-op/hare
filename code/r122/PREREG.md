# R122 — Sealed test of the engagement state (EN) on fresh data (pre-registered Dec 8 2026, before half B is opened)

## Why
- D120: lapse is "just π". The structure in no-move trials is in holding: holding rises over the session, comes in streaks, and drops after big surprises.
- D121: GD + EN (one shared k = 1) beat GD on the 335-person screen (all 11 sets) and held out on 1,116 development people: −4,627 BIC, 57% of people better, 9/10 sets.
- This round tests EN once on fresh sealed data from a different lab and a different task design.

## Data
- **Source:** Simoens et al., "Two time scales of adaptation in human learning rates" (eLife RP108223; OSF be4td). Ghent lab; crab-fishing continuous estimation task.
- **Design:** linear screen (% of width). Each block = one island visit, with a new hidden mean and noise level σ (6.25 / 12.5 / 18.75 %). Trial 1 is forced to centre.
  - Exp 1 (online, 50 people): 60 blocks × 10 trials.
  - Exp 2 (fMRI, 53 people): 60 × 8-trial blocks (+ 2-trial blocks, which drop out).
- **Split on arrival (Dec 8):** seed 2026120802, per experiment by participant file name. Half A: 25 + 26 = 51 (exploration). **Half B: 25 + 27 = 52 (sealed; per-file SHA-256 in LEDGER_simoens.json, verified before parsing).**
- **Looks at half B before opening:** file names only.

## Half-A pipeline check (exploration half; done in the cloud before freezing; disclosed here)
The analysis script (analyze122.py, with the criteria below) was written **before** the half-A results came in, and nothing was changed after them.
- Loader: exp 1 25 × 480 trials; exp 2 26 × 360; exact-zero share .34 / .21.
- **EN − GD −114 BIC, but people 18 better / 19 worse / 14 tied → H1 would FAIL on the majority clause.** By experiment: exp 1 −93, exp 2 −20.
- Behavior:
  - Stickiness (P(zero | zero) − P(zero | move)): observed .174; GD simulates .010, EN .024. EN is reliably closer (CI −.018..−.010) but captures little of it.
  - Drift (zero rate, last − first third): observed .078; GD .013, EN .017 (closer, CI −.007..−.002).
  - Profile error: GD 6.62, EN 6.10 (CI −1.10..+.28).
- Reported comparisons: EN − N21 −698 (31/51); EN − RBO-S −413; EN − Mish +162 (Mish better; the graded rate again doesn't help on a stationary-block task, as on Wall).
- **Expectation stated before opening:** on this task EN's fit gain is small and the majority clause may fail. Stickiness here is far larger than EN reproduces at k = 1. That is reported plainly whatever half B shows.

## Frozen model
- GD + EN exactly as D121: hold test |u|/s < θ·g_t, g_t = 1 + k·e_t, e_t = (.9·e_(t−1) + .1·[previous move was an exact zero])·(1 − r_(t−1)), **k = 1 (not refit)**. Still 5 per-person knobs.
- **Comparison base:** GD (R110). **Reported:** Mish (R99), RBO-S (R104b), N21 (R112 port).
- **Scoring:** harmonized (R115).
- **Simulation:** own knobs, 20 reps, common random numbers for GD and EN. EN's state uses the simulated previous move (closed loop).
- **Code:** FROZEN.txt (31 files: r122 code, the data ledger and the full import chain). run122.py verifies the hashes and refuses a second opening.

## Criteria (half B, n = 52; bar = 2 BIC/person = −104)
- **H1 (fit):** Σ(BIC_EN − BIC_GD) ≤ −104 AND more people better than worse (ties = people where EN changes nothing, i.e. θ = 0, excluded from both counts).
- **H2 (behavior, the mechanism's target):** group stickiness error |sim − observed| is reliably smaller for EN than GD (bootstrap 95% CI of err_EN − err_GD wholly below 0).
- **H3 (drift; reported, not required):** same test for session drift.
- **H4 (no collateral damage):** 12-cell profile error not reliably worse for EN (CI lower bound of EN − GD ≤ 0).
- **Verdict:** EN confirmed and adopted into HARE if H1, H2 and H4 pass. Otherwise "not confirmed by the pre-registered rule", reported plainly with what passed.

## Reported, not criteria
- By experiment. EN and GD vs N21, RBO-S, Mish.
- Observed vs simulated stickiness and drift values.

## Prior work (credits)
- Data: Simoens, Braem, Verbeke, Chen, Mattioni, Chai, Schuck & Verguts (eLife RP108223; OSF be4td).
- EN's choice-trace idea: Akaishi et al. 2014; Miller, Shenhav & Ludvig 2019. Perseveration in this task family: Bruckner et al. 2025. Surprise reset: Aston-Jones & Cohen 2005; Bouret & Sara 2005. Full list in d121-findings.md.

## Deviation (Dec 8, logged before any half-B result exists)
- **First opening attempt crashed while loading.** run122.py B verified all hashes, then the loader stopped on exp 1 participant 29 (in half B). The authors' sigma fix for that participant writes 6.25 into an integer column, which pandas 3 refuses (TypeError).
- That branch only runs for participant 29, who isn't in half A, so the half-A check never exercised it. My error: an untested branch.
- **What was seen:** only the error traceback. No fit ran, no results file was written, and no data values were printed. Half-B CSVs were parsed by the loader up to the crash.
- **Fix:** cast sigma to float before the authors' fix. No change to any model, constant, criterion or the half-A data. Tested on a synthetic file built from a half-A file. FROZEN.txt re-hashed (32 files, adding check122.py).
- **Added safeguard:** before half B, the PC reruns half A, and check122.py requires the PC fits to reproduce the cloud half-A fits exactly. Otherwise it aborts.

## Procedure
1. Vincent runs `run122.py A 16` → `check122.py` (must print OK) → `run122.py B 16` once → `analyze122.py B`.
2. Report H1–H4 first, then the full report.
3. Log the opening in data-ledger.md.
