# R105 — Second sealed test of Mish: Seow & Gillan 2020, half B (Dec 7 2026)

Pre-registered (claude/round105-prereg.md) before opening. 219 untouched people, Vaghi-design predictive-inference task (different lab and task from
development). Half-B file hash verified against the ledger before parsing. Opened once (on Vincent's PC). Half-A pipeline check ran first; no changes after it.

## Pre-registered verdict: **NOT CONFIRMED** (P1 fails; P2 fails; P3 passes)
- **P1 (fit vs M1S-h):** summed −704 (passes the −438 bar) but Mish better for only **102 of 219** (46.6%; needed > 50%) → **fail**.
- **P2 (vs every other model):** M1N −8,117 and textbook RBO −131,849 pass; **fair Bayesian RBO-S +379 better than Mish** (within noise, but not ≥ 438 worse) → fail.
- **P3 (behavior, own fits):** 4.25 vs 4.51 for M1S-h (−.25, CI [−.46, −.07]) → pass; Mish's group behavior is reliably better.

## Post hoc (after the verdict; explanation, not a re-score)
- The per-person losses are mostly tiny: 92 of the 117 losses are smaller than the BIC cost of Mish's extra dial (log 290 ≈ 5.7); median loss 4.7 vs median
  win −7.9. 62 losers have c = .45 — i.e., they don't need a per-person noise level and pay the penalty. The total gain comes from a minority (wins −1,212 vs
  losses +509).
- So on this task Mish's improvements over M1S-h are real in total and in group behavior, but carried by a minority of people; for most people the extra
  dial isn't earned.

## Across the two sealed tests
| | Foucault exp 2 (15, random walk) | Seow & Gillan (219, Vaghi task) |
|---|---|---|
| Mish vs M1S-h (total) | −1,057 (10/15 better) — pass | −704 (102/219 better) — fails the majority rule |
| Mish vs fair Bayesian | −4,875 (Mish better) | +379 (tie) |
| Mish vs textbook Bayesian | −45,767 | −131,849 |
| Behavior vs M1S-h | +.12 (equal) | −.25 (better) |
Honest headline: the response stage (perception noise, hold, update noise, lapse) generalizes strongly across labs and tasks; Mish's learning engine is
at least competitive with a matched Bayesian learner; Mish's specific gains over M1S-h (per-person noise, Gaussian detector) are real in total but carried
by a minority of people on the Vaghi task.

Files: PREREG.md, FROZEN.txt, LEDGER_seow.json, seal105.py, seal105_A.json, seal105_B.json, chart105.py/png. Data: halfA.csv (open), halfB_sealed.csv (now opened).
