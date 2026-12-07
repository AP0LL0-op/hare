# D92 — Within-person test: does full-jump spread follow the error-scaled or update-scaled noise law? (pre-registered Dec 7 2026, before any D92 result)

## Why
D91: error-scaled update noise (SD = ζ·|d̃|, ζ = .25) fits better than update-scaled (c·|u|, c = .45) by 2,888 BIC, but that comparison is between people
(within a person the two differ only by the fixed rate a). Full jumps give a within-person test because their gain is 1:
- update-scaled law → jump spread grows as c·|d| = .45·|d|
- error-scaled law → jump spread grows as ζ·|d| = .25·|d| (the same noise per unit of error as that person's ordinary moves, since ordinary c·a ≈ .25–.27)
M1S-h currently gives jumps a fixed spread f·s (perception noise only). Prior evidence: R32 (older model) found giving commits a size-scaled noise law
fit worse ("commits are two-part"), so a fixed spread may win.

## Variants (same 4 knobs; ordinary branch = M1S-h, c·|u| with c = .45; only the jump branch changes)
- **J0:** jump y ~ N(d, (f·s)²) — M1S-h as is.
- **JU:** jump y ~ N(d, (f·s)² + (.45·|d|)²).
- **JE:** jump y ~ N(d, (f·s)² + (.25·|d|)²).
Secondary (consistent law in both branches, reported): **MU** = JU (ordinary c·|u|) — identical to JU; **ME** = ordinary ζ·|d̃| (ζ = .25) + JE jumps.
Data: 8 development sets (963 people). Original M1S-h code. Foucault exp 2 not used.

## Pre-declared reading (primary: JU vs JE vs J0, summed BIC)
- **Error-scaled:** JE beats JU by ≥ 1,926 (2/person) AND beats J0 (ΔBIC < 0).
- **Update-scaled:** JU beats JE by ≥ 1,926 AND beats J0.
- **Jumps are separate:** J0 beats both by ≥ 1,926 (full jumps don't carry the update-noise law; fixed landing spread).
- Otherwise **not separated**.
Reported: by-set ΔBIC, share of people, ME vs M1S-h; behavior (one-step, shared + population) for the primary winner if it isn't J0.
