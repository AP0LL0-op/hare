# M0 — Locality audit of HARE v2 (Dec 10 2026)

Source: frozen code in AP0LL0-op/hare — code/r133/hare6_133.py (learn_k, verbatim D130), code/r62/noiseN.py (Noise), code/r54/m1w.py (frac, fade_add, add_dists), code/r110/graded110.py (rate), code/r95/swap95.py + r115/harm115.py (response likelihood). Standard: a quantity is local if it is computed inside the dynamics, at the place it is used, from that place's own inputs, its own stored state, and the broadcast D. Point-to-point wiring between parts is allowed but counted.

## Quantity-by-quantity

| # | Quantity (code) | What it is | Reads | Verdict |
|---|---|---|---|---|
| 1 | d | error = outcome − current prediction | outcome, own prediction | Local (comparison population). **But in fitting and in sim(), d is the participant's recorded error, not HARE's own** — see Finding 1. |
| 2 | Noise A, B (noiseN.Noise) | forgetting sums of w·d² and w (rate ETA) | d, weight w = 1 − r_t | Local integrator. Needs r_t from the detector (point-to-point). |
| 3 | S = A/B, dof ν = B; sh = √(S(2−a)/2) | learned error variance; world-noise scale | own A, B; knob a | Local. sh is sent to the detector AND the response stage (two extra wires). |
| 4 | Hazard H = (Σr + 1)/(t + 2) | running change rate | sum of past change beliefs; trial counter t | Local counter. Never forgets (t grows) — a choice, not a locality problem. |
| 5 | Change belief r = H·U / (H·U + (1−H)·g) | Bayes-style ratio | d, S (or S and ν), H, **U = 1/range** | Local given wires from noise unit + hazard. U is a task constant (screen range) — allowed under information parity but it is an input, not learned. g is a Student-t density (lgamma) — needs an approximation in neurons (divisive normalization). |
| 5b | **Two change beliefs when k ≠ 1** | learn_k computes r_t (Student-t) for the noise update and r_g (Gaussian) for H, q and the output | — | **Inconsistency**: with k = 1 (base learn) one belief is used everywhere; with k ≠ 1 two are computed. Neural version must pick one or justify two. |
| 6 | Commit share q = (c₀+1)/(c₁+2) | learned "did jumping pay off?" | fading sums of r·max(g,0), r·|g|, where g = (|next − a·d| − |next − outcome|)/sh | Local with an **eligibility trace**: must hold last r, last outcome and last ordinary-update prediction until the next outcome arrives. |
| 7 | D = q·r | broadcast | q, r | Local multiplicative unit; the one global broadcast. |
| 8 | Rate a_t = a + (1−a)·D; update u = a_t·d̃ | graded learning | D, d̃ | Local. |
| 9 | Reset branch: with prob D, jump to the outcome | all-or-none | D, outcome | Local; natural as a spike/attractor jump. |
| 10 | Perception noise d̃ = d + f·sh·ε | noisy error | sh, noise source | Local (needs sh at the response stage). |
| 11 | Hold: zero move if |u|/sh < θ (sigmoid, fixed softness BE) | holding | u, sh | Local divisive comparison (needs sh). |
| 12 | Scatter √((c·u)² + z0²), lapse π | response noise | u; **z0 fixed per task scale** | Local; z0 is a given constant. |
| 13 | Circular wrap (circ tasks) | geometry | task flag | Given by the task (fine), not learned. |
| 14 | `sh[:first] = sh[first]` | scale for trials before the first error | **future estimate** | **Non-causal** (uses a later value for the first trial(s)). Tiny effect; must be replaced by a prior/initial value. |
| 15 | Knobs a, θ, f, c, π, k | per-person constants | fitted offline over all trials | Not learning — measurement. Fine, but in an autonomous learner these must be fixed (or slowly learned) by the agent itself. |

## Findings
1. **HARE v2 has never run closed-loop.** Fitting and sim() feed it the participant's own recorded errors (d from the participant's predictions). An autonomous HARE must generate its own predictions and errors. First task in M1: run equation HARE closed-loop and check it still behaves sensibly (stability, recovery after change).
2. **Broadcast count:** D is the only global broadcast. But sh (learned noise scale) is also wired to two places (detector, response stage) and r goes back to the noise learner. These are point-to-point, not global — state the claim precisely: "one broadcast signal plus fixed point-to-point wiring."
3. **Fix before building:** the non-causal first-trial fill (#14) and the two-belief inconsistency when k ≠ 1 (#5b).
4. **Hard-for-neurons pieces:** Student-t density with lgamma (#5) → approximate (e.g., Gaussian with divisive normalization; check fit cost on development data). The commit trace (#6) needs a 3-value short-term memory per trial.
5. **Given constants (allowed, info parity):** U (range), z0, circularity, trial boundaries. Each must be an input the agent could sense in a sim.
6. **Nothing in HARE v2 requires global normalization, argmax readout, between-trial external bookkeeping or hand-built attractor weights** (contrast with SIAS v2 preprint). After fixes 3–4 it is fully local by the standard above.

## Next (M1)
Closed-loop equation HARE in a simple change-point tracking sim (its own predictions → its own errors), with the fixes above; then the spiking version.
