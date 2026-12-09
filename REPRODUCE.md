# Reproducing HARE

## 1. Check the frozen code

The sealed tests ran on code whose SHA-256 hashes were recorded before each test. Those files are kept byte-identical in `code/`.

```bash
cd code
sha256sum -c r104/FROZEN.txt   # sealed test 1: 24 files
sha256sum -c r105/FROZEN.txt   # sealed test 2: 11 of 12 files match here
```

The twelfth, `r105/LEDGER_seow.json`, is stored with hashed participant IDs (see Participant IDs below). `tools/setup_run.py` restores its exact original bytes from the raw data and reports whether it matches the frozen hash.

## 2. Make a runnable copy

The frozen code hard-codes its original paths. Rather than edit it (which would break the hashes), make a copy with the paths rewritten:

```bash
python3 tools/setup_run.py --raw data/raw --out run   # data layout: data/README.md
cd run
python3 build_data.py                                  # builds P7.pkl and P8.pkl from raw files
```

The only change in the copy is path strings. Model code and logic are untouched.

## 3. Rerun

```bash
cd run/r104 && python3 seal104.py B    # sealed test 1 (needs data/raw/foucault_exp2)
cd run/r105 && python3 seal105.py B    # sealed test 2 (needs data/raw/seow_gillan_2020)
```

Requirements: Python 3 with numpy, scipy and pandas. `seal104.py` uses 2 worker processes (about 22 s per person on 2 cores).

## Participant IDs

Recruitment-platform IDs (Prolific IDs in the Foucault datasets, including Foucault & Meyniel 2024, and worker codes in Seow & Gillan) are replaced throughout `results/` and `ledgers/` by `h` + the first 16 hex digits of SHA-256(`mish-v1|` + ID) (`tools/pseudo.py`). Lab-assigned study codes are kept. The hash is deterministic, so reruns from the original public data map onto the published IDs, and `tools/compare_results.py` applies it before comparing.

## Withheld per-person results

Per-person results for Nassar et al. 2021 and Loosen et al. 2024 are withheld until those authors agree to sharing derived fits (requested Dec 7, 2026). Seow & Gillan 2020 per-person results, including the full sealed test 2 results, are posted with the authors' permission. Group summaries for all datasets are public, and `tools/compare_results.py` compares a rerun against the summary when per-person rows are withheld. `tools/withhold.py` documents exactly what was removed. The same rule applies to the v2 results (R110–R133). In v2, per-person results for Wall & Cooper and Simoens et al. (OSF projects with no license) and Vaghi et al. 2017 (license not yet verified) are also withheld, pending the authors' permission. Their group summaries and the sealed-test verdicts are public.

## v2 notes

- The v2 runners hard-code the author's PC path `/home/apollo/biological computing/r110run/bc` (R111: `.../r111run/bc`); `tools/setup_run.py` covers v1 only, so rewrite that path to run v2 elsewhere.
- Ledger files are published with pseudonymized IDs. The `FROZEN*.txt` hashes of ledgers refer to the original files with platform IDs. The split scripts (`code/fm24/split_fm24.py`) regenerate the same person lists from the original archive.
- Raw data, the sealed zips and the unopened split C of Foucault & Meyniel 2024 are not in this repository.

## Verification record (Dec 7, 2026)

| Check | Result |
| --- | --- |
| Frozen files vs recorded hashes | 24/24 (R104) and 12/12 (R105) match; after ID hashing, the Seow ledger matches once restored by `setup_run.py` |
| `P8.pkl` rebuilt from raw vs analysed file | Identical (deep comparison, 0 differences); 963 sessions: 32, 39, 330, 219, 129, 90, 94, 30 |
| Sealed test 1 rerun from the runnable copy vs `results/seal104_B.json` | Identical summary (verdict CONFIRMED, all BIC differences, 10/15 better, behavior 1.99 vs 1.87) and identical per-person results; only run time differs |
| Sealed test 2 rerun from the runnable copy vs `results/seal105_B.json` (author's PC, 8 processes, 52 s) | Identical (verdict NOT CONFIRMED; vs M1S-h −704, 102/219 better; fair Bayesian +379; behavior 4.25 vs 4.51); frozen files 12/12 OK; half-B file hash matched the ledger |
