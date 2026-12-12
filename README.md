# HARE

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24958374.svg)](https://doi.org/10.5281/zenodo.24958374)

A local learner for noisy, changing feedback, benchmarked against human behavior on predictive-inference tasks.

HARE stands for Hold And REset. Inside the code, the v1 model is still called Mish (MiSh-L), after its predecessor M1S-h. Those names stay because the frozen files must remain byte-identical to their recorded hashes.

HARE is built only from local parts (each quantity is stored and updated where it is used) plus one global reset signal. It learns the noise level and the change rate itself; it is never told them.

The work has two tracks:

1. **Model of people (v1, v2, sealed tests).** HARE is fitted to each person's trial-by-trial predictions in published experiments and compared with existing models on held-out, pre-sealed data. Below.
2. **Autonomous learner, rebuilt as a brain-like circuit (current work).** HARE makes its own predictions in simulated change-point worlds and learns only from its own errors. No human data is used for training. It is being rebuilt step by step out of spiking neurons, synapses and local rules, and each step is tested once on a new held-out set. See [Current work](#current-work-closed-loop-spiking-hare).

## Goal

A learner that meets the human standard: the same information, the same constraints and the same kinds of errors as a person doing the same task. Beating the best statistical method is not the goal. The working bet is that a more brain-like substrate will produce more human-like learning on its own. Human data serve only as the scorecard for that bet, never as a training signal.

## Versions

**v2 (current, Dec 9 2026): graded HARE + jumpiness, 6 knobs.** the ordinary learning rate now rises with HARE's own change probability, a graded version of v1's all-or-none reset (R110/R111). Each person also gets one jumpiness setting k, which sets how readily a surprise counts as a change (D130/R133). Development notes for every v2 round are in `V2_NOTES.md`.

**v1 (Zenodo 10.5281/zenodo.24958375): Mish/MiSh-L, 5 knobs**, developed on 963 sessions (744 people) from 8 public datasets.

## Sealed tests

Each model was frozen and tested once on held-out data that had been split on arrival and sealed with SHA-256 hashes.

| Round | Sealed data | People | Question | Pre-registered verdict |
| --- | --- | --- | --- | --- |
| R104 | Foucault, Weber & Hunt, exp 2 | 15 | v1 HARE | Confirmed |
| R105 | Seow & Gillan 2020 | 219 | v1 HARE | Not confirmed |
| R111 | McGuire et al. 2014; Vaghi et al. 2017 | 32; 49 | graded rate | Confirmed on both |
| R116 | Wall & Cooper (helicopter, change-point + oddball) | 50 | graded HARE vs Nassar 2021 model | Beats Nassar 2021 (38/50); graded rate not confirmed on this task |
| R122 | Simoens et al. | 52 | engagement state | Not confirmed (not adopted) |
| R133 | Foucault & Meyniel 2024 (magnitude task) | 38 | jumpiness k (v2) | **Confirmed** (ΔBIC −1,517, Wilcoxon p = .0038) |

Failures are reported alongside successes. On the R133 sealed split, the noise-blind Nassar et al. 2021 model fits slightly better in total (+113 BIC), although HARE v2 fits more people better (23/38). One sealed split of Foucault & Meyniel 2024 (37 people) is still unopened and is reserved for the next version.

The pre-registrations are the `PREREG*.md` files in each round folder. They were frozen before each sealed test was opened, but they were not submitted to a public registry, so their timing is not independently verified.

The response stage (perception noise, a hold threshold, update noise that grows with the move, and lapses) builds on earlier models of the task, notably Nassar et al. (2021, *Brain*) and Bruckner et al. (2025, *Psychological Review*). Jumpiness is the local counterpart of the per-person likelihood weight in Nassar et al. (2021). He et al. (2025, bioRxiv) also pair local plasticity with a reset signal, in a detailed circuit model.

## Current work: closed-loop spiking HARE

All code is in `sim/closed_loop/`, and all write-ups are in `docs/closed_loop/`. Every rung follows the same steps:

1. Define a new held-out set before development starts.
2. Develop on 27 separate dev world types, broad first and then narrow.
3. Write a freeze doc before the held-out run.
4. Run the held-out set once.

"On top" means the lowest mean error among learners that are not told the true noise and change rate, and beating BOCPD (Adams & MacKay 2007, dev-tuned) in at least 5 of 8 worlds. "Cost" is the change in error against the previous rung, with per-session bootstrap 95% CIs.

| Rung | What became biological | Held-out set | On top? | Cost vs previous rung |
| --- | --- | --- | --- | --- |
| M3–M4 | 5-unit bank, local recruitment (rate code) | FINAL-2, -3 | yes, 7/8 | locality cost 0 |
| B1.3 | spike input, spike-sampled beliefs | FINAL-6 | yes, 6/8 | spikes cost 0 |
| B2 | millisecond LIF neurons + inhibitory interneurons | FINAL-7 | no, 4/8 | +0.08 vs B1.3 |
| B2.1 | high-conductance LIF state (Petrovici et al. 2016) | FINAL-8 | yes, 7/8 | +0.08 vs B1.3 |
| B3 | learned synapses | FINAL-9 | no, 4/8 | +0.19 (shelved) |
| B4 | separate neuromodulator organ (NE-like change rate, ACh-like noise), spike-coded messages | FINAL-10 | yes, 7/8 | −0.03 |
| C1 | recruitment through the circuit (least-active population resets) | FINAL-11 | yes, 8/8 | −0.005 |
| C2 | organ memory in integrator populations | FINAL-12 | yes, 8/8 | +0.04 (fragile to mistuning) |
| D1 | organ memory in continuous millisecond bistable-pool networks | FINAL-13 | yes, 6/8 | +0.17 (robust to ±0.5% mistuning) |
| E1 | unit memory in limited, noisy Hebbian/Bayesian synapses; priors in excitability | FINAL-14 | yes, 7/8 | +0.06 |
| E2 | continuously running inference circuit (no per-outcome reset); priors in limited, noisy intrinsic excitability | FINAL-15 | yes, 6/8 | −0.01 (none) |

On FINAL-15, E2 averaged 14.69 against BOCPD's 15.18. Per session it was −0.49 (95% CI −0.57 to −0.41) and better in 340 of 480 sessions. Running the circuit continuously cost nothing: E2 − E1 was −0.01 (95% CI −0.05 to +0.03). The whole biological build costs +0.33 against the identical-code rate bank. The rate bank has beaten BOCPD on every held-out set from FINAL-2 to FINAL-15. The recurring weak spot is heavy-tailed noise and outliers.

One finding from E2 development: ongoing activity alone could not carry the graded prior between outcomes (+1.27 on dev, with or without self-excitation). The prior is held instead in each population's intrinsic excitability, which is set locally from its own spikes and stored with the same noise and 8-bit limits as the synapses.

**People side check (exploratory, not a sealed test).** We ran every HARE version on the same Nassar et al. (2021) change-point sequences that 78 people saw. HARE errs about 22.1–22.5; people err 28.9 (E2: 22.4). HARE has no eyes, hands, fatigue or motor noise, so this gap is expected. It is why the human standard, not raw error, is the target.

**Full spiking is done.** As of E2, nothing in HARE is re-initialized between outcomes except a recruited unit's own population. All state lives in spiking neurons, limited synapses and limited excitability, updated by local rules.

## Next goals

1. **Emergence check.** Score every rung against people on the same sequences, using error patterns, not only error size, and see whether human-likeness rises as the substrate gets more biological.
2. **Human standard.** Give HARE the constraints a person has (perception noise, motor output, limited attention), and compare like with like.
3. **Write-up.** Archive the closed-loop work alongside v1 and v2.

## Repository layout

```
code/        one folder per round (v1: R24–R108, D86–D97; v2: D109–D134, R110–R133)
  r99/       v1 HARE (MiSh-L in the code), frozen for sealed tests R104/R105
  r104/      sealed test R104, textbook and fair Bayesian comparison models
  r105/      sealed test R105
  r110/      graded rate (GD)                    r111/  sealed test R111
  r112/      Nassar et al. 2021 model, Python port verified against the authors' MATLAB
  r115/      harmonized scoring (harm115.py: GD, comparison models, scoring)
  r116/      sealed test R116                    r122/  sealed test R122
  d130/      jumpiness k (development)           r133/  v2 HARE-6 and sealed test R133
  fm24/      Foucault & Meyniel 2024: split-on-arrival script and loader
  d134/      exploratory: HARE vs SIAS-style hard surprise gates (He et al.)
sim/closed_loop/  autonomous learner and spiking build (worlds, agents, C kernels, held-out runners final_m*.py)
docs/closed_loop/ plans, freeze docs and results for every closed-loop rung (M0–M5o)
V2_NOTES.md  index of every v2 round, the v2 model and known limitations
ledgers/     lockbox split records: seeds, person lists, SHA-256 of sealed files
results/     per-person fits and round summaries behind the reported numbers
tools/       setup_run.py (runnable copy with paths rewritten) and build_data.py (prepared data from raw)
```

To check the frozen code, rebuild the data and rerun the sealed tests, see `REPRODUCE.md`.

## Data

Raw data are not redistributed here. Get each dataset from its original source and place it under `data/raw/` (see `data/README.md`). Their licenses and terms belong to the original authors.

| Dataset | Source |
| --- | --- |
| Nassar et al. 2021, *Brain* (controls) | original authors' release |
| Nassar, Bruckner & Frank 2019, *eLife* | Dryad doi:10.5061/dryad.570pf8n |
| Loosen, Seow & Hauser 2024, *Behav Res Methods* | original authors' release |
| Bruckner et al. 2025, *Psychol Rev* | original authors' repository |
| Foucault, Weber & Hunt (exps 1–2) | github.com/cedricfoucault/infer-pred |
| Seow & Gillan 2020, *Sci Rep* | OSF 2z6tw |
| McGuire et al. 2014, *Neuron* | OpenNeuro ds003772 |
| Vaghi et al. 2017, *Neuron* | University of Cambridge repository |
| Wall & Cooper, "Changing contexts in predictive inference" | OSF fsxh5 |
| Simoens et al., "Two time scales of adaptation in human learning rates" (*eLife* RP108223) | OSF be4td |
| Foucault & Meyniel 2024, *Open Mind* | Zenodo 11180859 (ada-learn v1.0) |

## Licenses

- **Code:** Apache License 2.0 (`LICENSE`). Includes an explicit patent grant and patent-retaliation terms.
- **Text, figures, pre-registrations, findings and results files:** Creative Commons Attribution 4.0 International (`LICENSE-docs`).
- **Data:** not covered by either license; see the original sources. Per-person results for Nassar 2021, Loosen 2024, Wall & Cooper, Simoens et al. and Vaghi 2017 are withheld pending the authors' permission or license confirmation; Seow & Gillan 2020 results are posted with permission (see `REPRODUCE.md`).

## AI assistance

Code and analyses were written and run by Claude (Anthropic) under the author's direction. The author set the research questions, the pre-registration and lockbox rules, and every decision to adopt or reject a model.

## Citation

Archived on Zenodo. Version 2.0 (current, HARE v2): [doi:10.5281/zenodo.25015829](https://doi.org/10.5281/zenodo.25015829). Version 1.0 (v1 model): [doi:10.5281/zenodo.24958375](https://doi.org/10.5281/zenodo.24958375). All versions: [doi:10.5281/zenodo.24958374](https://doi.org/10.5281/zenodo.24958374). Citation details are in `CITATION.cff`.
