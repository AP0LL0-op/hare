# HARE

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24958374.svg)](https://doi.org/10.5281/zenodo.24958374)

A local learner for noisy, changing feedback, benchmarked against human behavior on predictive-inference tasks.

HARE stands for Hold And REset. Inside the code, the v1 model is still called Mish (MiSh-L), after its predecessor M1S-h. Those names stay because the frozen files must remain byte-identical to their recorded hashes.

HARE is built only from local parts (each quantity is stored and updated where it is used) plus one global reset signal. It learns the noise level and the change rate itself; it is never told them.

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
