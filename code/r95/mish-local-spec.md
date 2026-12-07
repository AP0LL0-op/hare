# MiSh-L — the local (hardware-form) version of M1S-h, equation level (after R95, Dec 7 2026)

Every quantity below is either **local state** (lives at a unit/synapse, updated from what that unit sees) or a **broadcast** (one global signal all units
hear). Fit: −2,677 BIC vs M1S-h on 963 development people, behavior equal at matched knobs (R95). Per-person traits: a, θ, f, lapse.

## Per trial
Error d = wrap(outcome − position).

**1. Error scale (local; D87).** Two leaky traces and their ratio:
A ← (1−η)A + w·d²,  B ← (1−η)B + w,  σ̂² = A/B,  s = σ̂·√((2−a)/2).
Admission gate w = 1 − r_t, r_t from a heavy-tailed (Student-t, dof = B) test: errors that look like change don't feed the scale; the gate loosens as evidence B grows.

**2. Change belief (local computation → feeds the broadcast; D87).** Gaussian test of d against σ̂²: r = H·U / (H·U + (1−H)·N(d; 0, σ̂²)); H = running change rate.

**3. Perception and gate (local, in adapted units; R88).** d̃ = d + f·s·ε (fixed intrinsic noise in units of s). Hold (no move) if |a·d̃|/s < θ.

**4. Reset (broadcast event; R94).** With probability q·r a global all-or-none event fires: full jump, y = d̃ (spread f·s). Not graded.
q = slow learned "trust the alarm" level (fraction of past jumps that paid off).

**5. Ordinary update (local, saturating rate noise; D93).** Otherwise y = (a + σ(a)·ξ)·d̃ with σ(a) = κ·√(a(1−a)), κ = .55. Noise vanishes at rate 1, so a
jump is the same law at full rate. Reading: k-of-N all-or-none units, κ = 1/√N → N ≈ 3 (interpretation, unchecked).

**6. Lapse (global state).** With probability π the response is skipped (y = 0).

## Grounding status
| piece | form | numbers left |
|---|---|---|
| scale traces + gate | grounded (D87) | η = .015 borrowed |
| change detector | grounded (Gaussian) | U (task) |
| f, θ | grounded (R88) | traits |
| reset event | grounded all-or-none (R94) | q's learning rule open |
| rate noise | form grounded (R89), saturating by parsimony (D93) | κ = .55 fitted |
| lapse | global state | trait |
Open check before the lockbox: own-knob population behavior (R95 caution). Sealed test: Foucault exp 2 half B, once, after grounding.
