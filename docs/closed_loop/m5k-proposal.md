# M5k proposal — closing the remaining non-spiking parts of B4, from existing work (Dec 11 2026; proposal only, nothing run)

## What's still not biological in B4
1. Unit recruitment is a rule (pick the weakest unit by a noisy softmax over −log weight).
2. The neuromodulator organ's internal estimates (hazard H, noise S) are leaky averages, not neural activity.
3. Synapses are set from local traces; learned synapses cost ~+0.2 (over-peaked fields in calm stretches).
4. No direct biological test of HARE's change signal.

## What already exists (Dec 11 search)
- **Recruitment = Adaptive Resonance Theory (Grossberg & Carpenter).** A mismatch between input and the best category's expectation triggers a reset. Categories are searched until one matches or a new one is created. A "vigilance" level sets how much mismatch is tolerated. In SMART, vigilance is controlled by mismatch-triggered acetylcholine release from nucleus basalis. → HARE's fresh population plus the ACh-like noise broadcast is already most of an ART reset. The missing piece is doing the reset and recruitment through the circuit.
- **LC/NE and learning rate:** Yu & Dayan (NE = unexpected uncertainty, ACh = expected); Sales et al. 2019 (PLoS CB, active inference): LC firing tracks prediction errors and feeds back to set the learning rate. LC fires at a 1–5 Hz baseline with phasic bursts (Nassar 2024 review). No off-the-shelf *spiking* LC model that learns a hazard rate was found. Existing models are algorithmic.
- **Bayesian synapses / Synaptic Filter (Aitchison et al. 2021; Jegminat et al. 2022, PLoS CB):** each synapse tracks a mean and an uncertainty. The uncertainty sets its learning rate and drifts back up over time. The filter also explains negative coupling between homo- and heterosynaptic plasticity. → This is the principled version of what B3 lacked: field width that can't collapse because per-synapse uncertainty keeps it honest.
- **Pupil as an LC readout in this exact task family:** Nassar et al. 2012 (30 people). Brief pupil changes tracked change-point probability; baseline pupil tracked uncertainty and individual hazard expectations; together they predicted learning rate. Filipowicz et al. 2020 (eLife, CC-BY) and a 2024 predictive-inference pupil study (PMC11681158, hazard .1) are newer. Data availability still to be checked.

## Proposal (in order)
**C1 — Recruitment through the circuit (ART-style reset).** When the fresh population's spikes cross a threshold set by the noise broadcast (vigilance = ACh-like), a reset pulse disinhibits the unit population that fired least in the window. That unit is re-imprinted from the current outcome by a one-shot plateau (BTSP-like), replacing the softmax rule. Fully spiking selection: least-active population, noisy by spikes. Cost measured vs B4.

**C2 — Spiking neuromodulator organ (phasic/tonic LC).** The LC population fires phasic bursts driven by the change signal. Its tonic rate holds the hazard estimate through a slow self-excitation/adaptation loop (a slow integrator in neural activity rather than a stored number). Same for an ACh population holding the noise level. Cost measured vs B4 (exact-state organ). Message populations as in B4 (500 neurons, ≤10 Hz).

**C3 — Pupil test (biological check, exploratory first).** Find an accessible predictive-inference dataset with trial-wise pupil. Run HARE on each person's outcomes; correlate HARE's phasic change signal with evoked pupil change and its tonic hazard/uncertainty with baseline pupil, trial by trial. If data exist, freeze the analysis before looking. This is the first test of HARE's internals against a body signal.

**C4 — Bayesian synapses (later).** Learned synapses with per-synapse uncertainty (Synaptic Filter). Revisit only after C1–C2, since synapses are the costliest part so far.

## Discipline
C1 and C2 each: define a FINAL set before dev (FINAL-11, FINAL-12), broad then narrow dev, freeze, run once, report cost vs B4 with CIs. C3: data check first; no model changes from pupil data.

Sources: Grossberg 2013 (Scholarpedia ART); Grossberg et al. 2016 (Front Neurosci, SMART/ACh vigilance); Yu & Dayan 2005; Sales et al. 2019 (PLoS CB 15:e1006267); Nassar 2024 (LC review, PMC11280330); Aitchison et al. 2021; Jegminat et al. 2022 (PLoS CB 18:e1009721); Nassar et al. 2012 (Nat Neurosci 15:1040); Filipowicz et al. 2020 (eLife 57872).
