# R88 — Swap 2: perception noise (f) and hold threshold (θ) in adapted units (pre-registered Dec 6 2026, before any R88 result)

## Equation audit (done before any fit)
M1S-h: d̃ = d + f·s·ε, u = a·d̃, hold if |u|/s < θ, s = σ̂·√((2−a)/2), σ̂² = A/B (the gated leaky error trace from term 1).
Adapted-unit form (R83 synthesis): a unit divides its input by an adapted gain g, adds fixed intrinsic noise, applies a fixed gate, and rescales its output:
  x = d/g, x̃ = x + f′·ε, hold if |a·x̃| < θ′, u = g·a·x̃.
With g = s: u = a(d + f′·s·ε) and |a·x̃| < θ′ ⇔ |u|/s < θ′. **Identical to M1S-h with f′ = f, θ′ = θ.**
With g = σ̂ (the raw error trace, which a unit can hold without knowing a): identical with f′ = f·√((2−a)/2), θ′ = θ·√((2−a)/2) — a per-person constant, so only
a reparameterization. **Audit verdict: M1S-h's f and θ already are fixed noise and a fixed gate in adapted units; the only empirical questions are which trace
supplies the gain.**

## Fitted variants (same 4 knobs and grids; detection, jump gain and hazard unchanged from M1S-h)
- **AU:** gain = raw gated trace σ̂ = √(A/B) for perception noise, hold and jump spread. Expected ≈ tie (differs only by grid quantization). Numeric check of the audit.
- **UG:** gain = an **ungated** trace of all errors (A_u ← (1−η)A_u + d², B_u ← (1−η)B_u + 1), i.e. plain variance adaptation to everything the unit sees
  (Fairhall-type), while detection keeps the gated estimate. Real question: can the normalizing gain be the simple ungated adaptation, or must it be the gated
  noise estimate? (D87 showed the gate matters for the scale that sets small moves.)
Data: 8 development sets (963 people). Original-code baseline (r80/pass80.py B0). One-step sims as R84 (shared = 2021-control medians, 20 reps, fixed seeds).

## Criteria (as R84)
- **Grounded:** summed ΔBIC vs M1S-h ≤ +2/person (≤ +1,926) AND shared behavior not reliably worse (bootstrap CI lower bound ≤ 0).
- **Better:** ΔBIC < 0 AND shared CI upper bound < 0.
- AU outcome expected grounded; if it is not, the audit is wrong or the grid matters, reported plainly.
- UG grounded → the hardware needs only one ungated adaptation for the gain (plus the gated trace for detection is not needed for it); UG fails → the gain must
  come from the gated (Student-t admitted) trace, so both f/θ and detection share term 1's trace.
