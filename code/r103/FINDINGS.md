# R103 — Form of q ("trust the alarm") in MiSh-L (Dec 7 2026)

Pre-registered (PREREG.md). Base: R99 MiSh-L (learned q). Run on Vincent's PC (~9 min).

## Result — unresolved (no pre-registered outcome met)
| form | Σ ΔBIC vs learned q | own-knob behavior vs learned (CI) |
|---|---|---|
| learned (current) | 0 | — |
| one shared constant, best q = .65 | +379 | +.25 [.13, .36] (worse) |
| derived from noise, q = .65 + .2·c | +330 | +.10 [−.09, .28] |
| per-person trait (6th knob) | −798 | −.08 [−.32, .13] |
- All four forms sit within ±1,926 on fit, so no form wins on fit. A shared constant fits about as well (+379) but reliably worsens group behavior.
- Per-person q differs by task: Loosen mostly .95 (jump whenever a change is likely), Bruckner 2–3 mostly .2 (rarely), others spread.

## Decision (not a finding)
Keep **learned q** for the frozen MiSh-L: it adds no parameter, passes behavior, and is cheap and local in hardware (a slow fading payoff counter sharing η).
The data can't tell it apart from a .65 constant on fit; the behavior cost of the constant is the only discriminating evidence. Task differences in q are noted.

Files: PREREG.md, run103.py, results103.json (PC), analyze103.py, summary103.json, chart103.py/png; r103_pc.zip = PC package.
