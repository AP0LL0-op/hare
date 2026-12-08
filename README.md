# HARE

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24958374.svg)](https://doi.org/10.5281/zenodo.24958374)

A local learner for noisy, changing feedback, benchmarked against human behavior on the predictive-inference ("helicopter") task.

HARE stands for Hold And REset. Inside the code, the model is still called Mish (MiSh-L), after its predecessor M1S-h; those names stay because the frozen files must remain byte-identical to their recorded hashes.

HARE is built only from local parts (each quantity is stored and updated where it is used) plus one global all-or-none reset signal. It was developed on 963 sessions (744 people) from 8 public datasets, frozen, and tested once on two sealed datasets:

| Sealed test | People | Pre-registered verdict |
| --- | --- | --- |
| Foucault, Weber & Hunt, exp 2 (random walk) | 15 | Confirmed |
| Seow & Gillan 2020 (Vaghi-design task) | 219 | Not confirmed |

The pre-registrations are the `PREREG.md` files in each round folder. They were frozen before each sealed test was opened but were not submitted to a public registry, so their timing is not independently verified.

The main finding concerns the response stage (perception noise, a hold threshold, update noise that grows with the move, and lapses). Response terms of this kind come from earlier models of the task, notably Nassar et al. (2021, *Brain*) and Bruckner et al. (2025, *Psychological Review*); the preprint measures how much they matter compared with the learning engine. He et al. (2025, bioRxiv) also pair local plasticity with a reset signal, in a detailed circuit model. See the preprint's "Earlier work" paragraphs.

Preprint: link to add.

## Repository layout

```
code/        one folder per round (R24–R108, D86–D97), each with PREREG.md, code and FINDINGS.md
  r99/       HARE (MiSh-L in the code), the frozen model used in both sealed tests
  r104/      sealed test 1, textbook and fair Bayesian comparison models, FROZEN.txt hashes
  r105/      sealed test 2, FROZEN.txt hashes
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

## Licenses

- **Code:** Apache License 2.0 (`LICENSE`). Includes an explicit patent grant and patent-retaliation terms.
- **Text, figures, pre-registrations, findings and results files:** Creative Commons Attribution 4.0 International (`LICENSE-docs`).
- **Data:** not covered by either license; see the original sources. Per-person results for two datasets (Nassar 2021, Loosen 2024) are withheld pending the authors' permission; Seow & Gillan 2020 results are posted with permission (see `REPRODUCE.md`).

## AI assistance

Code and analyses were written and run by Claude (Anthropic) under the author's direction. The author set the research questions, the pre-registration and lockbox rules, and every decision to adopt or reject a model.

## Citation

Archived on Zenodo. Version 1.0, the code behind the preprint: [doi:10.5281/zenodo.24958375](https://doi.org/10.5281/zenodo.24958375). All versions: [doi:10.5281/zenodo.24958374](https://doi.org/10.5281/zenodo.24958374). Citation details are in `CITATION.cff`.
