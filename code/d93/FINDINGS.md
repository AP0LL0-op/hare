# D93 — Saturating rate noise ("full chemical signal") (Dec 7 2026)

**Question.** D92 showed full jumps land with a fixed spread, so the size-scaled jitter lives in the partial-update (rate) step. Vincent: "so it's a full
chemical signal." If the rate is a saturating signal (fraction of receptors occupied / release sites firing), its noise shrinks to 0 as the rate nears 1
(binomial release: variance ∝ p(1−p); Markram 1997: CV falls with EPSP amplitude). Then full jumps need no exception: they are rate = 1 with no rate noise.

**Models** (same 4 per-person knobs, 963 development people, 8 sets; jumps spread f·s in all): spread of an ordinary update = σ(a)·|d̃|
- U (M1S-h): σ = .45·a; E (D91): σ = .25; **B:** σ = κ√(a(1−a)), κ ∈ {.45, .55, .65}; **L:** σ = λ·a(1−a), λ ∈ {.9, 1.1, 1.3}. PREREG.md written before runs.

## Result (pre-registered)
| model | Σ ΔBIC vs M1S-h | vs E | share better than M1S-h |
|---|---|---|---|
| E additive .25 | −2,888 | 0 | .55 |
| **B √, κ = .55** | **−2,864** | **+24** | .50 |
| B κ .45 / .65 | −1,206 / −893 | +1,682 / +1,995 | |
| L λ 1.1 (best L) | −1,424 | +1,464 | .48 |
| L λ .9 / 1.3 | +1,212 / −794 | | |

- **Verdict: tie with E** (+24, far inside ±1,926) → per PREREG, the saturating law is preferred on parsimony: it fits as well as the best law and makes a
  full jump the same law at rate 1, not an exception. Best κ = .55 (equals M1S-h's .45·a at a = .6).
- **Behavior, matched shared knobs (pre-registered check):** B 6.62 vs M1S-h 6.62, CI of difference [−0.00, 0.00]; E 6.70 (+.08, CI [.04, .13]); L +.02.
  **Caveat:** the shared knobs have a = .6, where B's σ (.269) ≈ M1S-h's (.270), so this check can't tell the two laws apart; it only shows no damage.
- **Behavior, own medians:** B worse (+.62 pp, CI [.30, .82]); E +.27, L +1.10. Per-set knob medians shift (e.g., Fou1 θ .25 vs .5, 2021 f .3 vs .5),
  the same median artifact as D91; plausible, not proven.

## Post hoc (after seeing the primary result)
- The tie is a cancellation: B wins big at a ≈ 1 (21 people with fitted a = .99: −1,906 vs E) and loses mildly across a = .45–.95 (≈ +1,900 summed).
- People's free-c fits (D90) don't show σ dropping at high a (median σ ≈ .22–.25 at a = .9–.99), but those fits are floor-censored: 37 of 110 people with
  a ≥ .95 sit at the lowest c tested (.15). Ambiguous, not support for either law.

## What it means
- A saturating rate signal with binomial-like noise is as good as the best fit so far, removes the jump exception, and has a known local mechanism
  (stochastic release / receptor occupancy). For the hardware rewrite it's the better-grounded choice. It is **not** shown to beat additive noise:
  between-person fits can't separate them.
- **Separating test:** within-person, the effective rate varies trial to trial only if the model lets a surprise push the rate up (Swap 4: detect/reset as a
  broadcast signal). Saturation predicts less spread on high-rate trials within the same person; additive predicts the same spread. So Swap 4 with the two
  noise laws is the natural next test.

Files: PREREG.md, swap93.py, run93.py, analyze93.py, expl93.py (post hoc), chart93.py/png, fits93.json, knobs93.json, sims93.json, summary93.json.
