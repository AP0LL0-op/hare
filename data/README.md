# Data

No raw data is stored in this repository. Download each dataset from its original source (see the top-level README) and lay it out as:

```
data/raw/
  nassar2021/x/Brain2021Code/realSubjects/Normal Controls/    Nassar et al. 2021 (controls)
  nassar_bruckner_2019/x/cannonBehavData_forDryad/ADL_*.mat   Nassar, Bruckner & Frank 2019
  loosen/pt1.csv, loosen/t2.csv                               Loosen, Seow & Hauser 2024
  bruckner/al_data/                                           Bruckner et al. 2025
  foucault_exp1/change-point-env/                             Foucault, Weber & Hunt, exp 1
  foucault_exp2/random-walk-env/                              Foucault, Weber & Hunt, exp 2
  seow_gillan_2020/halfA.csv, halfB_sealed.csv                Seow & Gillan 2020 (OSF 2z6tw), split per ledgers/LEDGER_seow.json
```

## Running

The frozen code in `code/` hard-codes its original paths and is left byte-identical so its hashes still verify. `tools/setup_run.py` makes a runnable copy with the paths rewritten and the raw data linked in; `build_data.py` then builds the prepared data. See `REPRODUCE.md`.

## Prepared data

`P7.pkl` holds the 7 original development sets, each built from raw files by `m1w.load` (`code/r54/m1w.py`). `P8.pkl` adds Foucault exp 1 (`code/r84/data84.py`). Rebuilt from raw, P8 matches the analysed file exactly.

## Lockbox ledgers

`ledgers/` holds the split records for the two sealed tests: seeds (Foucault exp 2: 20261206; Seow & Gillan: 20261207), person lists for each half, and SHA-256 hashes of the sealed files. Both sealed halves have been opened once and are now spent.

`BUNDLE_SHA256SUMS` lists hashes for every file in the original analysis bundle, including raw and prepared data files that are not redistributed here. It predates participant-ID hashing, so results and ledger files no longer match it, and participant IDs in its file paths are hashed.
