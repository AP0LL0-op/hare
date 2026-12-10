# HARE v2 — development notes, R109–R133 (Dec 8–9, 2026)

This index summarizes every v2 round. Rounds with a code folder have their prereg, code and (for the main rounds) `FINDINGS.md` in `code/`. Per-person results are in `results/`, with Nassar 2021 and Loosen 2024 rows withheld (see `REPRODUCE.md`). Rounds marked *(cloud)* were short exploratory analyses run in a temporary cloud workspace; their code wasn't kept, and only their findings are recorded here.

## The v2 model
HARE v2 = graded HARE (GD, R110/R111) + a personal jumpiness setting k (D130, confirmed in R133). It has six per-person knobs:

- a: base rate
- θ: hold threshold
- f: perception noise
- lapse
- c: update-noise scatter
- k: jumpiness

Everything else is learned by the model itself, including the noise level and the change rate. Code: `code/r133/hare6_133.py` (the candidate) on top of `code/r115/harm115.py` (GD and harmonized scoring).

## Sealed tests in v2
| round | data | question | verdict |
|---|---|---|---|
| R111 | McGuire 2014 (32), Vaghi 2017 (49) | graded rate (GD) vs Mish | Confirmed on both (old scoring) |
| R116 | Wall & Cooper, half B (50) | GD vs Nassar 2021 (N21) | GD beats N21 (−2,466, 38/50); graded rate not confirmed on this task |
| R122 | Simoens et al., half B (52) | engagement state (EN) | Not confirmed; not adopted |
| R133 | Foucault & Meyniel 2024, split B (38) | jumpiness k | **Confirmed** (−1,517, Wilcoxon p = .0038) |

## Round index
- **D109** (`code/d109`): decomposes where the fair Bayesian beat HARE after a change, which pointed to graded surprise sensitivity.
- **R110** (`code/r110`): the graded rate (GD). Confirmed on development data (screen + held-out confirmation).
- **R111** (`code/r111`): sealed test of GD on McGuire 2014 and Vaghi 2017. Confirmed, and GD adopted.
- **R112** (`code/r112`): Python port of the Nassar et al. 2021 model (bin_2CE). It's exact against the authors' MATLAB (6e-15). Parameter recovery passes; model recovery misses narrowly (76.5%).
- **R113** (`code/r113`): told-HARE. Being given the true noise is worth a lot on most datasets, but hurts on Foucault.
- **R114** (`code/r114`): probabilistic hold. Screen failed.
- **R115** (`code/r115`): harmonized scoring, with exact-zero moves scored as discrete outcomes in every model. All later comparisons use it.
- **D115** *(cloud)*: exploratory noise-floor (z0) refit check, including McGuire 2014 (already opened).
- **R116** (`code/r116`): sealed test on Wall & Cooper half B (see the table above).
- **D117–D118** (`code/d118`): GD's cost on Wall & Cooper is in oddball blocks, where participants were *instructed* to ignore big surprises. No gate fixes it without development losses. Closed as a v2 limitation.
- **D119** (`code/d119`): fitting the noise floor z0 per person doesn't pay; it stays fixed.
- **D120** *(cloud)*: lapse is "just π"; the structure in no-move trials is in holding, which is streaky and drifts.
- **D121** (`code/d121`): engagement state (EN) passed development screens.
- **R122** (`code/r122`): EN's sealed test on Simoens. Failed.
- **D123–D125** (`code/d123`; D124–D125 *(cloud)*): settling counter (SU, c = .5). Narrow held-out pass (−2.1/person). Its losses on Bruckner b1/b2 trace to task design (catch trials, announced blocks). Reported in R133 (−417); a candidate for the next version.
- **D127** *(cloud)*: information parity. HARE and every comparison model get exactly the inputs people had. Nassar 2019's context label is fair, since people were told; Wall's is not.
- **D128–D129** (`code/d129`): 11 people copy the last outcome, and they account for N21's development edge. Copying is graded by surprise and present from trial 1. A bolt-on copy probability fails.
- **D130** (`code/d130`): jumpiness k. Held-out −7.4 BIC/person, all datasets. Retest ρ = .27 (state-like).
- **D131** *(cloud)* and **D132** (`code/d132`, summary only; the 82 MB fit tensor is omitted): k overlaps moderately with θ and f, but no knob can be merged away.
- **R126** (`code/r126`): exploratory audit of all 1,685 people with noise-aware and noise-blind comparison models. HARE beats N21 and RBO-S overall either way.
- **R133** (`code/r133`, `code/fm24`): 3-way split of Foucault & Meyniel 2024 on arrival, information-parity manifest, sealed test of HARE-6. Confirmed.
- **D134** (`code/d134`, exploratory, after v2 was fixed): HARE v2 vs the surprise-gating rule of He et al. (2025, bioRxiv; SIAS), tested inside HARE (their circuit code is not public). HARE fits better than every gate (fixed, adaptive, learned-noise, noisy adaptive) in all 20 dataset splits; with HARE's commit share added, the learned-noise hard gate comes within a median of +7 BIC/session. Split C not used.

## Known limitations (v2)
- **Instructed oddballs** (Wall & Cooper): people were told to ignore large surprises; HARE has no instruction input.
- **Short stationary blocks** (Simoens): HARE has no within-block decline in uncertainty; N21 and the Bayesian models are favored there by design.
- **Between-session feedback** (Foucault & Meyniel 2024): people saw the true positions after each session; no model is given this.
- **N21 on Nassar-lab tasks, McGuire 2014, Vaghi OCD patients, and Foucault & Meyniel 2024 split B (+113):** the Nassar 2021 model fits these better or about the same, with 3–4 more parameters.
- **k is state-like:** it varies across sessions, so a learnable session state is the principled next form.

## Remaining sealed data
Foucault & Meyniel 2024 split C (37 people with magnitude data), reserved for the next major version. Ledger: `ledgers/LEDGER_fm24.json` (IDs pseudonymized).
