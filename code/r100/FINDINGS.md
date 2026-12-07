# R100 — Do MiSh-L's traits co-vary the way the neurochemistry predicts? (Dec 7 2026)

Predictions from research-r100-neurochemistry.md, pre-registered (PREREG.md). Traits: R99 MiSh-L fits (a, θ, f, lapse, c) + q (mean learned jump trust).
Control: refits of data simulated from knobs shuffled across people (2 replicates) — fitting alone produces correlations of only −.10 to +.06; recovery
ρ .85–.98. Run on Vincent's PC (80 s). Effects = observed Spearman ρ − null ρ, bootstrap CIs.

## Result
| prediction | effect [95% CI] | verdict |
|---|---|---|
| P1 noise c ~ lapse > 0 (both tonic NE) | +.18 [.11, .25] | **supported** |
| P2a c ~ q < 0 (tonic NE suppresses resets) | +.27 [.20, .34] | opposite |
| P2b lapse ~ q < 0 | +.04 [−.04, .11] | no evidence |
| P3 rate a ~ c > 0 (one gain for rate and noise) | −.38 [−.45, −.30] | opposite |
| P4 threshold θ ~ c ≈ 0, θ ~ lapse ≈ 0 (θ dopaminergic, separate) | +.22, +.25 | not supported |
| P5 test–retest of c, lapse ≥ a | a .58, θ .60, c .47, q .46, f .38, lapse .31 | not supported |

## What it means
- **The chemical map as written mostly fails** (1 of 6). No support for "tonic NE suppresses resets" or "θ is a separate dopamine trait".
- **Noise level c is a hub:** noisier people learn more slowly (−.38, replicates D90), hold more (+.22), lapse more (+.18) and trust resets more (+.27).
  With D81's "reluctance" factor (θ, lapse, −a) this looks like one broad **precision/engagement** dimension rather than separate chemicals per trait.
- These correlations are real person-level structure, not fitting artifacts (null ≈ 0).
- **Derivation route:** the strongest link is rate ← noise. D90's exploratory slope (−.36) was close to optimal compensation (−.27). If a person's rate is
  set by their own noise level, a can be derived from c, cutting a trait. That is the next pre-registered test.
- q is computed from a and the person's own error history (not a free trait); its links run partly through that.

Files: PREREG.md, run100.py, results100.json (PC), analyze100.py, summary100.json, chart100.py/png; r100_pc.zip = PC package.
