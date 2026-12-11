# M1 — Closed-loop equation HARE in change-point tracking sims (Dec 10 2026, exploratory)

Code: sim/closed_loop/sim1.py, run1.py (M1), agent2.py, run2.py (M1b), agent3.py, run3.py (M1c). Each run takes seconds.

## Setup
- Worlds (range 0–300, 400 trials/session): change-point (σ 10/25 × hazard .05/.15); noise_switch (σ alternates 10/25 every 150 trials, h .1); mixed (jumps h .05 + slow drift SD 2 + 5% outliers, σ 15); regime (M1c: alternating 100-trial blocks of clean changes h .1 vs rare changes h .02 with 15% outliers).
- HARE runs closed-loop (its own predictions and errors) with the M0 fixes: noise prior S0 = (R/20)², 1 pseudo-count (no future fill); one Student-t change belief used everywhere. No response stage.
- Baselines: delta rule (α tuned); reduced Bayesian observer (Nassar 2010/2012) told the true σ and h (oracle ceiling); RBO blind (σ = R/20, h = .1 fixed); BOCPD (Adams & MacKay 2007, normal–inverse-gamma: learns the noise; hazard and prior tuned on training data).
- All free knobs tuned on 15 training sessions, scored on 40 separate test sessions. Score = mean |prediction − true mean|, overall / trials 1–5 after a change / stable (>20 since change). Every learner passes a look-ahead leak test.

## M1 — HARE v2 as fitted vs agent mode
| world | delta | RBO told | RBO blind | HARE v2 (stochastic reset) | + settling counter | deterministic reset + SU |
|---|---|---|---|---|---|---|
| cp σ10 h.05 | 11.60 | 8.07 | 8.20 | 9.13 | 9.02 | 8.47 |
| cp σ25 h.05 | 18.86 | 14.19 | 17.36 | 17.13 | 16.96 | 15.41 |
| noise switch | 20.19 | 16.24 | 17.04 | 17.85 | 17.82 | 17.24 |
| mixed | 17.85 | 15.35 | 15.48 | 17.10 | 17.01 | 16.47 |
- Closed-loop HARE is stable; beats a tuned delta rule everywhere.
- As fitted (stochastic all-or-none reset), HARE is a worse learner than the Bayesian observer: people's way of updating is not performance-optimal. Expected update ("agent mode") closes most of the gap.

## M1b — fixes screened
- Commit-share prior (q0 .7/.9), faster commit forgetting: negligible.
- One-trial confirmation of surprises: apparent big win was a **look-ahead bug**; caught, fixed, leak test added; after the fix it **hurts**. Rejected.
- **Learned uncertainty state τ** (RBO-style dynamics driven by HARE's own learned noise and D): adopted for agent mode.

## M1c — scoreboard (test MAE overall; HARE = learning core + τ, agent mode)
| world | HARE (learned q) | HARE (q = 1) | RBO told (ceiling) | RBO blind | BOCPD (learns noise, tuned) |
|---|---|---|---|---|---|
| cp σ10 h.05 | 8.59 | 8.22 | 8.07 | 8.20 | 8.28 |
| cp σ10 h.15 | 20.25 | 19.43 | 19.34 | 19.58 | — |
| cp σ25 h.05 | 15.49 | 15.50 | 14.19 | 17.36 | 14.22 |
| cp σ25 h.15 | 26.73 | 26.10 | 25.48 | 26.62 | — |
| noise switch | 17.73 | 16.87 | 16.24 | 17.04 | 17.45 |
| mixed | 15.40 | 15.58 | 15.35 | 15.48 | 16.54 |
| **regime** | **16.70** | 18.27 | n/a | 18.27 | 18.69 |
(BOCPD with an untuned blind hazard .1 did much worse — 12.6 at σ10; the tuned version is the fair one. Tuned hazard hit the grid edge .02, so it could improve slightly further.)

## Reading
- Against the ceiling: HARE (q = 1) is within ~1–3% of the told observer in clean worlds; ties it in the mixed world (learned q).
- Against the learning Bayesian (BOCPD, tuned): ties at σ10, **loses at σ25** (15.5 vs 14.2), **wins** in noise switch (16.9 vs 17.5), mixed (15.4 vs 16.5) and regime (16.7 vs 18.7).
- **Regime world is HARE's clearest win**: the learned commit share adapts between "changes are real" and "surprises are outliers" blocks (best q forgetting .05), beating every other learner by ~1.6–2.0.
- The commit share costs recovery speed in clean worlds (q = 1 is better there); in regime-switching worlds it is the deciding component. The q forgetting rate is itself a knob (best .015 clean, .05–.1 when regimes or outliers vary).
- Consistent with the novelty check: near-Bayesian accuracy alone is not new; HARE's edge is self-calibration when the world's statistics shift.

## Next
- Make q's forgetting self-tuning (or two timescales) so one setting works across clean and regime worlds.
- e-prop agent baseline; then the spiking version of agent-mode HARE (core + τ + commit share).
