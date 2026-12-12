# Closed-loop HARE (M0–M5)

HARE as an autonomous learner: it makes its own predictions in simulated change-point worlds and learns from its own errors. No human data is used anywhere in this folder. All worlds are synthetic, generated from fixed seeds.

Write-ups (plans written before each held-out run, then results): `docs/closed_loop/`.

**Update:** the spiking build has continued past M5/B1.3 through B2 → E2 (FINAL-7 to FINAL-15), with runners `final_m5f.py`–`final_m5o.py` and agents `agent19.py`–`agent27.py` (C kernels `lif.c`, `lif2.c`, `nmpool.c`). The top-level `README.md` has the current table and goals. The sections below describe the state at FINAL-6.

## Headline (M5, FINAL-6 held-out set, run once)
A spiking version of the 5-unit bank (`agent18.run_bank1` with spike input, spike-sampled beliefs, smooth synaptic-bump likelihood):

| | Mean error | Worlds won vs BOCPD |
|---|---|---|
| HARE spiking bank (B1.3) | **15.783** | 6/8 |
| HARE rate bank (same code, spiking switches off) | 15.793 | |
| BOCPD (Adams & MacKay 2007, learns noise, dev-tuned) | 16.123 | — |

Per session: −0.340 (95% CI −0.410 to −0.269), better in 322/480 sessions. The cost of spikes vs the identical-code rate bank: −0.010 (95% CI −0.037 to +0.017), i.e. zero.

## Held-out record (each set defined in advance, run once)
| Set | Candidate | Result vs BOCPD |
|---|---|---|
| M2 FINAL | single-unit HARE | tie (not on top) |
| FINAL-2 | 5-unit bank (M3) | won, 7/8 |
| FINAL-3 | bank with local recruitment (M4) | won, 7/8, locality cost 0 |
| FINAL-4 | spiking B1 | tie (rate banks won) |
| FINAL-5 | spiking B1.2 | narrow win, 6/8 |
| FINAL-6 | spiking B1.3 | won, 6/8, spike cost 0 |

Known limit (pinned): heavy-tailed noise and outliers are the recurring loss pattern.

## Reproduce
Run from this folder (Python 3, numpy, scipy):

```
python3 final_m5e.py  # FINAL-6, ~60 s
python3 final_m5c.py  # FINAL-5
python3 final_m5.py   # FINAL-4
python3 final_m4.py   # FINAL-3, ~30 s
python3 final_m3.py   # FINAL-2
python3 final_m2.py   # M2 FINAL (not on top: a tie)
```

`final_m2.py`–`final_m4.py` write JSON to the current folder; `final_m5*.py` write to `results/`. `results/` holds the outputs of the original runs. FINAL-3, -4, -5 were re-run from the repo copy and reproduced exactly.

## Main files
- `sim1.py`: worlds, delta rule, reduced Bayesian observer (RBO), scoring.
- `agent3.py`: BOCPD (normal–inverse-gamma).
- `agent10.py`: best single-unit agent-mode HARE (M2).
- `agent11.py`: two-node HARE (M2 round 6).
- `agent13.py`: unit bank (M3).
- `agent14.py`: unit bank with local recruitment (M4).
- `agent15.py`: rung A, neural-arithmetic approximations (Gaussian likelihood, leaky hazard, neural noise).
- `agent16.py`: first spiking bank (B1/B1.2) with diagnostic flags.
- `agent17.py`: "integrate, don't replace" variant (rejected).
- `agent18.py`: one code path for the rate and spiking banks. All switches off reproduces agent15 exactly. Spiking B1.3 = `inp="spikes", lik="bump", post="spikes"`.
- `dev_bench.py`: the 27 development world types (seeds 500000+) and the leak test.
- `diag3.py`–`diag7.py`: research diagnostics (M3, M5).
- `bocpd_tune.py`: the wider BOCPD tuning used from M3 on.
- `round*.py`, `run*.py`: development rounds and the M1 runs. These are exploratory and selected on dev worlds only.

Note: early scripts (`run1`–`run7`, `round1`–`round6`) were written for one-off runs and may write output paths or print formats that differ slightly from the final scripts.
