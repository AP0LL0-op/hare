# R94 — Swap 4: change detection as a graded broadcast vs a coin flip, × saturating vs additive rate noise (pre-registered Dec 7 2026, before any R94 result)

## Paper check (done first, s4/audit_q.py, no fitting)
- q (learned jump trust) ≈ .66 when r ≥ .9; varies across people (.32–.95) and tasks (.42–.75); within person SD ≈ .07 → slow level; kept as is.
- Coin flip (jump with prob q·r, else rate a) has mean rate a + (1−a)·q·r = the graded rate. Models differ only in update **shape** on uncertain trials
  (16% of trials have .1 < r < .9). Context shift (Razmi & Nassar) reduces to graded with a linear readout → not fitted.

## Models (4 per-person knobs a, θ, f, lapse; 963 development people, 8 sets; same code path for all four)
- **M-add / M-sat (coin flip, = D93's E and B55):** jump with prob q·r (spread f·s), else u = a·d̃, spread σ(a)·|d̃|.
- **G-add / G-sat (graded broadcast):** no jump branch; rate a_t = a + (1−a)·q·r; u = a_t·d̃; hold if |u|/s < θ; spread σ(a_t)·|d̃|.
- σ_add = .25; σ_sat(a) = .55·√(a(1−a)) (D93 constants, not refit).

## Criteria (bar ±1,926 summed BIC = 2/person)
1. **Shape:** G vs M within each noise law. Graded supported if better by ≥ 1,926 in both laws; coin flip supported if worse by ≥ 1,926 in both; else mixed/tie.
2. **Noise law within person:** G-sat vs G-add. Saturation supported if G-sat better by ≥ 1,926; additive if worse by ≥ 1,926; else tie.
   If coin flip is supported in (1), this comparison is reported but **not** read as evidence (it would be conditional on a rejected shape).
3. **Behavior** (matched shared knobs = M1S-h's 2021 medians for all; one-step sims, 20 reps, fixed seeds): the overall best model must not be reliably
   worse than M1S-h (bootstrap CI lower bound ≤ 0). Own-median behavior reported, not decisive (known median artifact).
Secondary (pre-declared): per-trial log-lik differences at each person's best fit, summed by q·r bin (<.1, .1–.5, ≥.5), for G−M and sat−add.
Sanity: M-add and M-sat BIC must reproduce D91 E25 / D93 B55 totals.
