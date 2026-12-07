# D87 — Where does the evidence-weighted surprise test do its work? (pre-registered Dec 6 2026, before computing)

Purpose: close Swap 1 (term 1: error scale) so the hardware rewrite can continue. In M1S-h the surprise test's output r is used in two places:
(a) **detection**: jumps (q·r), hazard, jump-gain learning; (b) **scale feeding**: each error enters the scale estimate with weight 1 − r.
R84: replacing the Student-t test with a Gaussian one (NT) costs 6,141 BIC. D86 (exploratory): the gain sits mostly on small errors, suggesting (b).

## Variants (same 4 knobs, same estimator; only which r goes where)
- **DW:** detection uses the Gaussian r; scale weights use the t-test r.
- **WD:** detection uses the t-test r; scale weights use the Gaussian r.
Data: 8 development sets (963 people). Fits only (BIC). Gain = ΔBIC(NT − M1S-h) = 6,141.

## Pre-declared reading
- DW recovers ≥ 75% of the gain (ΔBIC(DW − M1S-h) ≤ .25·6,141) and WD < 50% → **tails matter for scale feeding** (which errors count as noise).
- WD ≥ 75% and DW < 50% → **tails matter for detection**.
- Both ≥ 50% → **both**; neither ≥ 50% → **interaction** (only the combination works).

## What this decides for the rewrite
Term 1 is closed as grounded either way (leaky traces, ratio, count-dependent tails; research-r85). D87 says where the hardware version needs the
evidence-weighted tails: in the gate that admits errors to the scale trace, in the change detector, or both.
