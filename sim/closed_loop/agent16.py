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

def run_bank_spiking(x, K=5, Ni=100, sig_in=3., in_spikes=200., Ns=300., nu0=10., hs=.7, h0=.05, htau=100.,
                     eta_s=.02, s0=R / 20., alpha=.5, Tn=.3, kappa=0., smooth=False, recruit="adapt", noise="leaky", post="spikes", inp="spikes", com_mode="synaptic", lik_mode="synaptic", seed=0, log=False):
    rng = np.random.default_rng(seed)
    c = np.linspace(0, R, Ni); dc = c[1] - c[0]
    prof = lambda mu, sd: (lambda p: p / p.sum())(np.exp(-.5 * ((c - mu) / sd) ** 2))
    W = np.tile(np.ones(Ni) / Ni, (K, 1)); cnt = np.zeros(K); g = np.zeros(K); g[0] = 1.; live = np.zeros(K, bool)
    mex = np.full(K, R / 2.); SSx = np.zeros(K); adapt = np.zeros(K); H = h0; S = s0 * s0; NA = s0 * s0; NB = 1.; n = len(x); P = np.empty(n); LOG = []
    for t in range(n):
        com = W @ c                                                # each unit's decoded mean (readout synapses)
        if com_mode == "exact": com = mex.copy()
        P[t] = float(g @ com) / g.sum() if live.any() else R / 2.
        # input spikes
        lam = in_spikes * prof(x[t], sig_in); sp = rng.poisson(lam).astype(float); tot = sp.sum()
        xh = float(sp @ c / tot) if tot > 0 else x[t]
        if inp == "exact": xh = x[t]
        # drives: overlap of synapses with input spikes (per spike), novelty = flat synapses
        # effective synapses: learned profile blended with a broad component (width from broadcast noise) centred on the
        # unit's own mean; the broad part dominates while the unit is young (nu0 pseudo-counts)
        fr = (cnt / (cnt + nu0))[:, None]
        broad = np.array([prof(mk, math.sqrt(S + sig_in ** 2)) for mk in com])
        Weff = fr * W + (1 - fr) * broad
        drive = (Weff @ sp) / max(tot, 1.) / dc                    # ~ likelihood density
        if lik_mode == "scalar":                                   # DIAGNOSTIC: rung-A Gaussian from scalar stats
            s2u = (nu0 * S + SSx) / (nu0 + cnt); vu = s2u * (1 + 1 / np.maximum(cnt, 1e-9))
            drive = np.exp(-.5 * (xh - com) ** 2 / vu) / np.sqrt(2 * math.pi * vu)
        if smooth:                                                 # DIAGNOSTIC: Gaussian from the synapses' moments
            var = np.maximum(W @ (c * c) - com ** 2, 1e-6); s2 = (nu0 * S + cnt * var) / (nu0 + cnt)
            v = s2 * (1 + 1 / np.maximum(cnt, 1e-9)) + sig_in ** 2
            drive = np.exp(-.5 * (xh - com) ** 2 / v) / np.sqrt(2 * math.pi * v)
        drive = np.where(live, drive, 0.)
        d0 = 1. / R
        Hu = hs * H
        num = np.append((1 - Hu) * g * drive, Hu * d0 * g.sum())   # divisive inhibition: rates proportional to num/sum
        rate = num / num.sum() if num.sum() > 0 else np.append(np.zeros(K), 1.)
        spk = rng.poisson(Ns * rate)                               # spike counts of the K units + novelty population
        share = (spk + alpha * np.append(live, True)) / (spk.sum() + alpha * (live.sum() + 1))
        if post == "exact": share = rate
        su, s_new = share[:K], share[K]
        # noise learner (broadcast): signal-weighted squared errors of the units
        raw = spk[:K] / max(spk.sum(), 1)                          # raw spike shares (no smoothing) for learning signals
        if post == "exact": raw = rate[:K]
        e2 = float(raw @ (xh - com) ** 2); ws = float(raw.sum())
        if noise == "sums":
            NA = (1 - eta_s) * NA + e2; NB = (1 - eta_s) * NB + ws; S = NA / NB
        else:
            S = (1 - eta_s) * S + eta_s * (e2 / max(ws, 1e-9)) if ws > 1e-6 else S
        # local learning in each unit's synapses
        pin = sp / tot if tot > 0 else prof(x[t], sig_in)
        if kappa > 0: pin = prof(xh, math.sqrt(sig_in ** 2 + kappa * kappa * S))   # tuning broadened by broadcast noise (gain control)
        cnt = cnt + raw; eta = np.where(live, raw / np.maximum(cnt, 1e-9), 0.)
        W = W + eta[:, None] * (pin[None, :] - W)
        dmx = xh - mex; SSx = SSx + raw * dmx * dmx * np.where(cnt > 0, (cnt - raw) / np.maximum(cnt, 1e-9), 0.); mex = mex + eta * dmx
        # adaptation: active units become harder to recruit
        adapt = .8 * adapt + spk[:K] / Ns
        g = su.copy()
        # recruitment through novelty burst: least-adapted unit (noisy WTA) captures the new outcome
        free = np.where(~live)[0]
        if len(free): j = int(free[0])
        else:
            z = (-np.log(np.maximum(g, 1e-300)) if recruit == "weight" else -adapt) / Tn; z -= z.max(); p = np.exp(z); p /= p.sum(); j = int(rng.choice(K, p=p))
        W[j] = pin; mex[j] = xh; SSx[j] = 0.; cnt[j] = 1.; g[j] = s_new; live[j] = True; adapt[j] = 1.
        g = g / g.sum()
        H += (s_new - H) / htau
        if log: LOG.append((H, math.sqrt(S), s_new))
    return (P, np.array(LOG)) if log else P
