"""B3: agent19's LIF bank (B2.1) with LEARNED synapses instead of synapses set from each unit's mean and spread.

Each unit k owns a synaptic efficacy vector Q[k] over the Ni input neurons (kept normalized: homeostatic scaling). The LIF window uses
log(Q[k]*Ni) as the input -> unit-k weights (log-ratio vs uniform), as in B2.1.
Plasticity (trial-level form of a Nessler-style Hebbian rule; fixed point = the unit's input distribution):
  every live unit, after each outcome:  Q[k] <- (1 - 1/c_k) Q[k] + (1/c_k) D_k,   c_k = outcomes since the unit was recruited (own count)
  D_k = the outcome's input-spike pattern (pre-synaptic counts) spread to neighbouring synapses with a Gaussian kernel of variance
        kap2 = a1*S + a2*2*S/c_k  (S = shared learned noise; spread narrows as the unit matures: heterosynaptic neighbour spread).
  On recruitment the new unit's synapses are imprinted from that outcome alone (c = 1).
Variant A ("pure", a1 = a2 = 0): plain Hebbian histogram of input spikes. Variant B: neighbour spread.
Weight floor qmin: synapses can't go below qmin/Ni (bounds the log-likelihood -> heavier tails).
Width constant in the tonic bias uses the variance of the unit's own synaptic profile (corr="syn") or the rate-coded v (corr="v").
Variant R (read=(b1, b2), with a1 = a2 = 0): synapses store the plain Hebbian histogram; the effective input field is that histogram
spread across neighbouring synapses at USE time with variance b1*S + b2*2*S/c_k (dendritic cross-talk that narrows as the unit
matures). Unlike B, past outcomes are re-read with the current spread, so old wide imprints don't leave fat tails.
Variant P (nu0p > 0): the effective field also mixes in a default broad profile (shared noise S, centred on the synapses' own
centroid) with weight nu0p/(nu0p + c_k), the synaptic analogue of the noise prior's pseudo-counts.
Everything else is agent19 / B2.1 unchanged (noise + hazard learners, unit mean for readout, M4 recruitment)."""
import math, numpy as np
from sim1 import R
from agent19 import lif_counts, LIF0

def run_bank3(x, K=5, nu0=10., hs=.7, h0=.05, htau=300., eta=.02, s0=R / 20., T=.3, seed=0, Ni=100, sig_in=3., in_spikes=200., alpha=.5,
              lif=None, a1=0., a2=1., qmin=1e-6, corr="syn", read=None, nu0p=0., setbump=False, log=None):
    lifp = dict(LIF0, **(lif or {})); lifp["n_expected"] = in_spikes
    n = len(x); P = np.empty(n); rng = np.random.default_rng(seed); srng = np.random.default_rng(seed + 11); lrng = np.random.default_rng(seed + 23)
    cg = np.linspace(0, R, Ni); D2 = (cg[:, None] - cg[None, :]) ** 2
    prof = lambda mu, sd: (lambda p: p / p.sum() if p.sum() > 1e-300 else np.full(Ni, 1e-300))(np.exp(-.5 * ((cg - mu) / sd) ** 2))
    def spread(pin, kap2):
        if kap2 < 1e-6: return pin.copy()
        Km = np.exp(-.5 * D2 / kap2); Km /= Km.sum(0, keepdims=True)            # column-normalized: each presynaptic spike conserves mass
        d = Km @ pin; return d / d.sum()
    m = np.full(K, R / 2.); c = np.zeros(K); SS = np.zeros(K); w = np.zeros(K); w[0] = 1.; Q = np.full((K, Ni), 1. / Ni)
    A, Bn = s0 * s0, 1.; Hl = h0
    for t in range(n):
        S = A / Bn; H = Hl
        P[t] = float(w @ m) if c.max() > 0 else R / 2.
        live = c > 0
        sp = srng.poisson(in_spikes * prof(x[t], sig_in)).astype(float); tot = sp.sum()
        xt = float(sp @ cg / tot) if tot > 0 else x[t]
        pin = sp / tot if tot > 0 else prof(x[t], sig_in)
        s2 = (nu0 * S + SS) / (nu0 + c); v = s2 * (1 + 1 / np.maximum(c, 1e-9))
        Hu = hs * H
        lr = np.zeros((K + 1, Ni)); bias = np.full(K + 1, -1e9)
        for k in np.flatnonzero(live):
            Qe = Q[k] if read is None else spread(Q[k], read[0] * S + read[1] * 2 * S / c[k])   # dendritic spread at use (variant R)
            if nu0p > 0:                                                         # variant P: default broad profile around own centroid, fades with experience
                mq0 = Q[k] @ cg; Qe = (nu0p * prof(mq0, math.sqrt(S * (1 + 1 / c[k]))) + c[k] * Qe) / (nu0p + c[k])
            if setbump: Qe = prof(m[k], math.sqrt(v[k]))                         # control: B2.1's set synapses through this code path
            lr[k] = np.log(np.maximum(Qe, qmin / Ni) * Ni)
            if corr == "syn":
                mq = Qe @ cg; Vk = max(float(Qe @ (cg - mq) ** 2), 1.)
            else: Vk = v[k]
            bias[k] = math.log(max(w[k], 1e-300)) + math.log(1 - Hu) + (sig_in ** 2 / (2 * Vk) if corr else 0.)
        bias[K] = math.log(Hu)
        cnt, nI = lif_counts(sp, lr, bias, lifp, lrng.integers(1 << 62))
        sh = (cnt + alpha * np.append(live, True)) / (cnt.sum() + alpha * (live.sum() + 1))
        wpost, pc = sh[:K], sh[K]
        if log is not None: log.append(dict(t=t, Q=Q.copy(), m=m.copy(), v=v.copy(), live=live.copy(), sh=sh))
        e2 = float((wpost * (xt - m) ** 2).sum()); ws = float(wpost.sum())
        A = (1 - eta) * A + e2; Bn = (1 - eta) * Bn + ws
        gk = np.where(live, 1., 0.)
        cn = c + gk; k_ = np.where(cn > 0, gk / np.maximum(cn, 1e-9), 0.)
        d = xt - m; SS = SS + gk * d * d * (c / np.maximum(cn, 1e-9)); m = m + k_ * d
        for k in np.flatnonzero(live):                                           # synaptic plasticity, every live unit
            Q[k] = (1 - 1 / cn[k]) * Q[k] + (1 / cn[k]) * spread(pin, a1 * S + a2 * 2 * S / cn[k])
        c = cn
        w = wpost.copy()
        ex = np.where(live, -np.log(np.maximum(w, 1e-300)), 1e300)
        if T > 0 and live.all():
            z = (ex - ex.max()) / T; p = np.exp(z); p /= p.sum(); j = int(rng.choice(K, p=p))
        else: j = int(np.argmax(ex))
        w[j] = pc; m[j] = xt; c[j] = 1.; SS[j] = 0.
        Q[j] = spread(pin, a1 * S + a2 * 2 * S)                                  # imprint on recruitment
        w /= w.sum(); Hl += (pc - Hl) / htau
    return P
