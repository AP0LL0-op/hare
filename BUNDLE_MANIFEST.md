# Mish write-up bundle — code, data, results (assembled Dec 7 2026)

Everything needed to reproduce the Mish results reported in the Project docs (R84–R108). SHA-256 for every file: SHA256SUMS.

## code/
One folder per round or module (R24–R108, D86–D97), as used in the analyses. Modules hard-code the path /home/claude/bc; to run elsewhere, rewrite that
path (the PC packages r99_pc … r108b3_pc in archive/ did this automatically: copy + path rewrite, see build99.sh pattern in the handoff).
Key files:
- **Mish (MiSh-L, frozen for the sealed tests):** r99/swap99.py (fit/sim), r95/swap95.py (Gaussian detector + evidence gate), r80/pass80.py + r62/noiseN.py
  + r54/m1w.py (noise layer, scoring), r84/data84.py (development data loader, reads data/prepared/P8.pkl).
- **Comparison models:** d93/swap93.py ("U" = M1S-h), r62/noiseN.py (M1N), r104/rbo104.py (textbook reduced Bayesian), r104/rbos104.py (fair Bayesian, RBO-S).
- **Sealed tests:** r104/seal104.py (Foucault exp 2), r105/seal105.py (Seow & Gillan); frozen hashes in r104/FROZEN.txt, r105/FROZEN.txt.
- Every round folder has its PREREG.md and FINDINGS.md.

## data/prepared/
- P8.pkl — the 8 development sets as person records (Nassar 2021 controls, Nassar 2019, Loosen sessions 1–2, Bruckner 1–3, Foucault exp 1), built from raw/.
- halfA.csv, halfB_sealed.csv, LEDGER_seow.json, README.txt — Seow & Gillan 2020 task data split on arrival (seed 20261207; both halves now opened).
- LEDGER_foucault_exp2.json — Foucault exp 2 split (seed 20261206; both halves now opened).

## data/raw/
- nassar2021/ — Nassar et al. 2021 (Brain), controls only.  nassar_bruckner_2019/ — 2019 dataset.  loosen/ — Loosen et al. 2024 (pt1, t2).
- bruckner/ — Bruckner et al. 2025 repo data (al_data) + LICENSE.  foucault_exp1/ — Foucault, Weber & Hunt 2026 change-point env + LICENSE.
- foucault_exp2/ — Foucault et al. random-walk env (sealed-test data, R104).
Licenses/terms belong to the original authors. For a public release, link to the original repositories rather than redistributing raw files.

## results/
Per-person fits and summaries behind the reported numbers: Mish fits (R99), M1S-h/additive (D91), saturating (D93), free c (D90), Bayesian validation
(R104a/b), sealed tests (seal104_A/B, seal105_A/B), round summaries (R94–R108), dial screen (R108). Large intermediates (e.g., R108 shrinkage tables, 310 MB)
are omitted; they regenerate from code.
