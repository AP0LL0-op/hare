# Closed-loop HARE (M0–M4)

HARE as an autonomous learner: it makes its own predictions in simulated change-point worlds and learns from its own errors. No human data is used anywhere in this folder. All worlds are synthetic, generated from fixed seeds.

Write-ups (plans written before each held-out run, then results): `docs/closed_loop/`.

## Headline (M4, FINAL-3 held-out set, run once)
A bank of 5 local units, with recruitment through excitability and noisy winner-take-all inhibition (`agent14.run_bank_local`):

| | Mean error | Worlds won vs BOCPD |
|---|---|---|
| HARE bank, local recruitment | **15.557** | 7/8 |
| BOCPD (Adams & MacKay 2007, learns noise, dev-tuned) | 16.101 | — |

Per session: −0.544 (95% CI −0.621 to −0.470), better in 364/480 sessions. The cost of making recruitment local vs argmin was 0.000. It replicates the M3 result on a different held-out set (FINAL-2: 7/8, −0.71).

## Reproduce
Run from this folder (Python 3, numpy, scipy):

```
python3 final_m4.py   # FINAL-3, ~30 s
python3 final_m3.py   # FINAL-2
python3 final_m2.py   # M2 FINAL (not on top: a tie)
```

Each script writes its JSON to the current folder. `results/` holds the outputs of the original runs.

## Main files
- `sim1.py`: worlds, delta rule, reduced Bayesian observer (RBO), scoring.
- `agent3.py`: BOCPD (normal–inverse-gamma).
- `agent10.py`: best single-unit agent-mode HARE (M2).
- `agent11.py`: two-node HARE (M2 round 6).
- `agent13.py`: unit bank (M3).
- `agent14.py`: unit bank with local recruitment (M4).
- `dev_bench.py`: the 27 development world types (seeds 500000+) and the leak test.
- `diag3.py`, `diag4.py`, `diag5.py`: M3 research diagnostics.
- `bocpd_tune.py`: the wider BOCPD tuning used from M3 on.
- `round*.py`, `run*.py`: development rounds and the M1 runs. These are exploratory and selected on dev worlds only.

Note: early scripts (`run1`–`run7`, `round1`–`round6`) were written for one-off runs and may write output paths or print formats that differ slightly from the final scripts.
