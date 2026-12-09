# R110 — Graded learning rate inside Mish/HARE (Dec 8 2026)

Pre-registered (PREREG.md). Screen = 284 of 1,400 development people (20%, stratified by dataset × Mish-rate tercile; sample110.json). Confirmation = the other 1,116, GD only, with no re-selection. The integrity check was exact in both phases: refitted Mish = stored fits.

## Verdict: CONFIRMED on development data (all criteria pass in both phases)
GD: ordinary rate a_t = a + (1 − a)·D_t, where D_t is Mish's own reset probability. It has 5 knobs and no new parameters. Adoption was provisional until a fresh sealed test (R111).

| | Screen (284) | Confirmation (1,116) |
|---|---|---|
| ΔBIC vs Mish, all (bar 2/person) | **−1,967** (−6.9/person) | **−6,471** (−5.8/person) |
| ΔBIC vs Mish, dev / Seow | −1,275 / −692 | −4,324 / −2,147 |
| ΔBIC vs fair Bayesian RBO-S, dev / Seow | −5,043 / −774 | **−15,310 / −1,518** |
| share of people better fit than with Mish | 75% | 76% |
| behavior dev: GD vs Mish [95% CI of difference] | 3.77 vs 4.37 [−0.94, −0.10] | 3.67 vs 4.08 [−0.66, −0.18] |
| behavior Seow | 2.68 vs 4.07 [−1.70, −1.09] | 2.84 vs 4.06 [−1.33, −1.08] |

On the screen, GR (the Nassar 2010 form) also passed, but GD was better, so only GD was confirmed.

## Mechanism check (fit gain by surprise size |d|/scale, + = GD better)
| | 0–0.5 | 0.5–1 | 1–2 | 2–3 | 3–5 | 5+ |
|---|---|---|---|---|---|---|
| screen dev | −97 | +422 | +305 | +61 | −42 | +627 |
| screen Seow | +45 | +87 | +168 | +69 | +95 | +229 |
| confirm dev | +543 | +1,224 | +1,050 | +178 | +8 | +1,320 |
| confirm Seow | +20 | +436 | +759 | +124 | +235 | +574 |

- The predicted gains on moderate surprises (0.5–3) appear in both phases.
- Not predicted: about 30–40% of the gain comes from large surprises (5+).

Credits: Nassar et al. 2010, 2021; Bruckner et al. 2025; McGuire et al. 2014.
