"""M5 rung B1: spiking unit bank (Poisson spike counts per trial, idealized divisive inhibition).

What is spiking / synaptic here:
- The outcome arrives as Poisson spike counts across Ni tuned input neurons (Gaussian tuning, width sig_in).
- Each unit's belief is stored ONLY in its synapses W_k (a weight profile over input neurons, summing to 1).
  The unit's drive is the overlap of its synapses with the input spikes, which approximates a Gaussian likelihood whose
  width = the spread of the inputs it has averaged (the noise it has seen) plus tuning width.
- Each unit's prior weight is its excitability gain g_k. Units fire Poisson spikes at rates proportional to
  g_k * drive_k / (sum over all units + novelty), i.e. divisive inhibition. The spike shares are the posterior.
- A novelty population with flat synapses (drive ~ uniform) and gain H is the "new segment" hypothesis.
- Recruitment: when novelty fires, the unit with the lowest recent activity (least adapted, plus noise) is recruited.
  Its synapses are set to a bump at the decoded input, blurred by the broadcast noise width sqrt(S).
- Learning: W_k <- W_k + eta_k * share_k * (input profile - W_k), with eta_k = 1/(nu0 + c_k) and c_k its own spike-share
  count (plasticity that slows with age).
Broadcast scalars (leaky integrators): hazard H, noise S. Readout: prediction = sum_k g_k * centre_of_mass(W_k).
"""
import math, numpy as np
from sim1 import R

def run_bank_integrate(x, K=5, Ni=100, sig_in=3., in_spikes=200., Ns=300., nu0=10., hs=.7, h0=.05, htau=100.,
                     eta_s=.02, s0=R / 20., alpha=.5, Tn=.3, kappa=0., smooth=False, mode="noisy", seed=0, log=False):
    rng = np.random.default_rng(seed)
    c = np.linspace(0, R, Ni); dc = c[1] - c[0]
    prof = lambda mu, sd: (lambda p: p / p.sum())(np.exp(-.5 * ((c - mu) / sd) ** 2))
    W = np.tile(np.ones(Ni) / Ni, (K, 1)); lw = np.full(K, -np.inf); cnt = np.zeros(K); g = np.zeros(K); g[0] = 1.; live = np.zeros(K, bool)
    adapt = np.zeros(K); H = h0; S = s0 * s0; n = len(x); P = np.empty(n); LOG = []
    for t in range(n):
        com = W @ c                                                # each unit's decoded mean (readout synapses)
        P[t] = float(g @ com) / g.sum() if live.any() else R / 2.
        # input spikes
        lam = in_spikes * prof(x[t], sig_in); sp = rng.poisson(lam).astype(float); tot = sp.sum()
        xh = float(sp @ c / tot) if tot > 0 else x[t]
        # drives: overlap of synapses with input spikes (per spike), novelty = flat synapses
        # effective synapses: learned profile blended with a broad component (width from broadcast noise) centred on the
        # unit's own mean; the broad part dominates while the unit is young (nu0 pseudo-counts)
        fr = (cnt / (cnt + nu0))[:, None]
        broad = np.array([prof(mk, math.sqrt(S + sig_in ** 2)) for mk in com])
        Weff = fr * W + (1 - fr) * broad
        drive = (Weff @ sp) / max(tot, 1.) / dc                    # ~ likelihood density
        if smooth:                                                 # DIAGNOSTIC: Gaussian from the synapses' moments
            var = np.maximum(W @ (c * c) - com ** 2, 1e-6); s2 = (nu0 * S + cnt * var) / (nu0 + cnt)
            v = s2 * (1 + 1 / np.maximum(cnt, 1e-9)) + sig_in ** 2
            drive = np.exp(-.5 * (xh - com) ** 2 / v) / np.sqrt(2 * math.pi * v)
        drive = np.where(live, drive, 0.)
        d0 = 1. / R
        Hu = hs * H
        # evidence neurons: each unit's spikes measure its likelihood (drive), NOT its prior weight
        if mode == "noisy":
            q = np.append(np.where(live, drive, 0.), d0); q = q / q.sum()
            cnt_sp = rng.poisson(Ns * q)
            ev = np.log((cnt_sp + .5) / Ns)                        # log-likelihood estimate from spike counts
        else:
            ev = np.log(np.maximum(np.append(np.where(live, drive, 0.), d0), 1e-300))
        # hidden belief state (log-weights held in facilitation/excitability) integrates the evidence
        lwu = np.where(live, lw + np.log(1 - Hu) + ev[:K], -np.inf)
        lnew = np.log(Hu) + ev[K] + (np.log(np.exp(lw[live] - lw[live].max()).sum()) + lw[live].max() if live.any() else 0.)
        allw = np.append(lwu, lnew); mx = allw.max(); Z = mx + np.log(np.exp(allw - mx).sum())   # shared (subtractive in log) inhibition
        post = np.exp(allw - Z); su, s_new = post[:K], post[K]
        spk = np.append(rng.poisson(Ns * su), 0)                   # output spikes (for adaptation only)
        # noise learner (broadcast): signal-weighted squared errors of the units
        raw = su                                                   # learning signals from the hidden belief state
        e2 = float(raw @ (xh - com) ** 2); ws = float(raw.sum())
        S = (1 - eta_s) * S + eta_s * (e2 / max(ws, 1e-9)) if ws > 1e-6 else S
        # local learning in each unit's synapses
        pin = sp / tot if tot > 0 else prof(x[t], sig_in)
        if kappa > 0: pin = prof(xh, math.sqrt(sig_in ** 2 + kappa * kappa * S))   # tuning broadened by broadcast noise (gain control)
        cnt = cnt + raw; eta = np.where(live, raw / np.maximum(cnt, 1e-9), 0.)
        W = W + eta[:, None] * (pin[None, :] - W)
        # adaptation: active units become harder to recruit
        adapt = .8 * adapt + spk[:K] / Ns
        g = su.copy()
        # recruitment through novelty burst: least-adapted unit (noisy WTA) captures the new outcome
        free = np.where(~live)[0]
        if len(free): j = int(free[0])
        else:
            z = -adapt / Tn; z -= z.max(); p = np.exp(z); p /= p.sum(); j = int(rng.choice(K, p=p))
        W[j] = pin; cnt[j] = 1.; g[j] = s_new; live[j] = True; adapt[j] = 1.
        g = g / g.sum(); lw = np.where(live, np.log(np.maximum(g, 1e-300)), -np.inf)
        H += (s_new - H) / htau
        if log: LOG.append((H, math.sqrt(S), s_new))
    return (P, np.array(LOG)) if log else P
