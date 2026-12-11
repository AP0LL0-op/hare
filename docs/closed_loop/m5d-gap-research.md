# M5 — research into the spiking bank's gap (Dec 10 2026, dev worlds only, no fixes adopted)

> **Correction (later the same night, see m5e-plan-freeze.md):** findings 2 and 4 below were wrong. They came from comparing two separately written code paths (agent16 vs agent15). On one code path (agent18), the histogram-shaped synaptic likelihood is the whole gap (+0.27). A smooth synaptic bump removes it. This doc is kept as the record of what was believed at the time.

Question: why does the spiking bank (B1.2, dev 17.960) trail the rate bank (rung A 17.804, M4 17.777)?
Method: diagnostic flags in agent16 that swap single spiking pieces for exact versions. Code: agent16.py (com_mode, lik_mode, post, inp, noise flags), diag6.py, diag7.py, results/diag6_*.json, diag7_*.json.

## Results (dev mean / calm)
| Variant of the same code | Mean | Calm |
|---|---|---|
| B1.2 frozen (spike input, synaptic mean + likelihood, spike-sampled posterior, leaky noise learner) | 17.960 | 8.042 |
| + exact running-mean readout | 17.960 | 8.042 (identical: the synaptic centre of mass IS the running mean) |
| + scalar Gaussian likelihood (rung-A form) | 18.293 | 7.483 |
| + exact posterior (no spike sampling), both swaps | 19.171 | 7.735 |
| + exact input too | 19.164 | 7.729 |
| All exact, noise learner as ratio of sums, ν0 10 hs .7 | 17.970 | 7.900 |
| All exact, ratio of sums, ν0 5 hs .5 | 18.016 | 7.740 |
| All exact, leaky noise learner, ν0 10 hs .7 | 19.149 | 7.729 |
| Spiking B1.2 with ratio-of-sums noise learner | 18.005 | 8.480 |
| All exact, near-deterministic WTA (T .001) | 17.958 | 7.877 |

## Findings
1. **Spikes themselves cost ~nothing.** The spiking bank (17.960) equals the same code with every spiking piece swapped for its exact version (17.95–17.97, with the right noise learner).
2. **The synaptic storage is not a handicap.** Its mean readout is exactly the running mean. Its histogram-shaped likelihood does better than a scalar Gaussian inside this code (17.96 vs 18.29). *(Wrong; see the correction above.)*
3. **There's a strong interaction.** The leaky noise learner is catastrophic with exact posteriors (19.15) but fine with spike-sampled posteriors (17.96). The ratio-of-sums learner is the reverse: good with exact posteriors, slightly worse with spikes. Spike sampling spreads posterior weight, which keeps a per-trial-normalized noise estimate stable.
4. **The remaining ~0.15–0.17 vs rung A is a code-path difference, not spiking.** Even all-exact agent16 sits at ~17.95 vs 17.80 for agent15. WTA noise is ruled out. I didn't find the specific line. *(Resolved later: one code path, agent18, shows the cost is the synaptic histogram likelihood.)*
5. The FINAL-5 "cost of spikes" (+0.249 vs M4) should be read as mostly this code-path residual plus noise-learner choice, not a cost of spiking per se.
