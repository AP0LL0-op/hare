# D87 — Where does the evidence-weighted surprise test do its work? → Term 1 closed

Cloud workspace, Dec 6 2026. PREREG before computing. 8 development sets (963 people). Fits only.

## Result — reading: "scale feeding" (pre-declared rule)
| variant | detection uses | scale weights use | ΔBIC vs M1S-h | share of the t test's 6,141 gain recovered |
|---|---|---|---|---|
| NT (R84) | Gaussian | Gaussian | +6,141 | 0% |
| **DW** | Gaussian | **t test** | **−151** | **102%** |
| WD | t test | Gaussian | +5,500 | 10% |
- DW ties M1S-h (better in 2021, 2019, Loosen 1–2; worse in B1, B2, Fou1; total −151, not tested for significance; not adopted).
- WD loses almost the whole gain.

## What it means
- The heavy-tailed, evidence-weighted test matters for **which errors are admitted into the noise-scale estimate**, not for change detection. The change
  detector works as well with a plain Gaussian test.
- This explains D86: the gain sits on small errors because the scale sets how small errors are held and moved.
- **Term 1 (error scale) is closed as grounded** for the rewrite: two leaky traces (Σw·d², Σw), their ratio (divisive normalization), a simple Gaussian change
  detector, and an evidence-weighted gate on what feeds the scale trace. Open assumption carried forward: the gate's tails narrow as evidence accumulates
  (plausible, research-r85; not directly observed).

## Hardware spec update (term 1)
- Scale trace: A ← (1−η)A + w·d², B ← (1−η)B + w; s² = A/B.
- Admission gate: w = 1 − r_t, with r_t from a heavy-tailed test whose width depends on B (Student-t, dof = B).
- Change detector: Gaussian test against s² (enough; no heavy tails needed).

Files: d87_code.zip (PREREG.md, check87.py, raw87.json, d87.json, FINDINGS.md).
