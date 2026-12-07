# D93 — Saturating rate noise ("full chemical signal") vs proportional and additive rate noise (pre-registered Dec 7 2026, before any D93 result)

## Idea (Vincent + Claude, converged)
D92: full jumps land with a fixed spread; the jitter lives in the partial-update (rate) step. If the rate is a saturating signal (fraction of receptors
occupied / release sites firing), its trial-to-trial SD shrinks toward 0 as the rate approaches 1 (binomial release: variance ∝ p(1−p); Markram 1997:
CV falls with EPSP amplitude). Then full jumps (rate = 1) carry no rate noise automatically — the D92 result falls out of one law.

## Models (ordinary update u = a_t·d̃ with a_t = a + σ(a)·ξ, so spread = σ(a)·|d̃|; jumps: spread f·s in all models, as M1S-h)
- **U (M1S-h):** σ(a) = .45·a (proportional). Needs a jump exception (D92: a scaled law in jumps fails).
- **E (D91):** σ(a) = .25 (additive). Needs a jump exception.
- **B (binomial-like):** σ(a) = κ·√(a(1−a)); κ ∈ {.45, .55, .65} (κ = .55 matches U at a = .6). Jump exception not needed (σ(1) = 0).
- **L (logistic-like):** σ(a) = λ·a(1−a); λ ∈ {.9, 1.1, 1.3} (λ = 1.1 matches at a = .6). Jump exception not needed.
Best κ and best λ on their grids = the B and L models (one group constant each, chosen as c and ζ were). Same 4 per-person knobs. 8 development sets, 963 people.
U and E fits reused from D91 (identical code path).

## Criteria
- **Saturating supported:** best of B/L beats E (the current best) by ≥ 1,926 summed BIC AND beats U, AND behavior with **matched shared knobs** (M1S-h's
  2021 medians for every model, avoiding D91's median artifact) is not reliably worse than U (bootstrap CI lower bound ≤ 0).
- **Tie with E:** within ±1,926 of E → saturating form is as good as additive and is preferred on parsimony (no jump exception), reported as such.
- **Worse:** ≥ 1,926 worse than E → saturation not supported by the between-person pattern.
Reported: by-set ΔBIC, share of people, population behavior (own medians), and the implied σ(a) curve vs the free-c pattern from D90 (σ = c·a by a bin).
