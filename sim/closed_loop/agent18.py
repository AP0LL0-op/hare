"""M5 one code path: the rate bank (agent15) with spiking switches. All switches off == agent15 exactly.
inp="spikes":  the outcome arrives as Poisson counts over Ni tuned input neurons; the decoded value is used everywhere.
lik="synaptic": each unit's likelihood is the overlap of its synaptic profile W_k with the input spikes (young units blend in a
               broad profile of width sqrt(S + sig_in^2), weight nu0 pseudo-counts). The unit mean is its running mean, which
               equals the synaptic centre of mass (verified in diag6).
post="spikes": posterior weights are re-sampled each trial from Poisson spike counts (Ns total) with baseline alpha.
gain="all" (default, run-length semantics: every live unit learns from every outcome) or "posterior" (learning scaled by the
               unit's posterior share, as the first spiking code did).
noise="sums" (ratio of forgetting sums, default) or "leaky" (per-trial normalized estimate).
"""
import math, numpy as np
from sim1 import R, U
from agent13 import lt

def run_bank1(x, K=5, nu0=10., hs=.7, h0=.05, htau=300., eta=.02, s0=R / 20., T=.3, seed=0, lik="gauss",
              inp="exact", post="exact", gain="all", noise="sums", Ni=100, sig_in=3., in_spikes=200., Ns=300., alpha=.5):
    n = len(x); P = np.empty(n); rng = np.random.default_rng(seed); srng = np.random.default_rng(seed + 11)
    cg = np.linspace(0, R, Ni); dc = cg[1] - cg[0]
    prof = lambda mu, sd: (lambda p: p / p.sum() if p.sum() > 1e-300 else np.full(Ni, 1e-300))(np.exp(-.5 * ((cg - mu) / sd) ** 2))
    m = np.full(K, R / 2.); c = np.zeros(K); SS = np.zeros(K); w = np.zeros(K); w[0] = 1.; W = np.tile(np.ones(Ni) / Ni, (K, 1))
    A, Bn = s0 * s0, 1.; Sl = s0 * s0; Hl = h0
    for t in range(n):
        S = A / Bn if noise == "sums" else Sl
        H = Hl
        P[t] = float(w @ m) if c.max() > 0 else R / 2.
        live = c > 0
        if inp == "spikes":
            sp = srng.poisson(in_spikes * prof(x[t], sig_in)).astype(float); tot = sp.sum()
            xt = float(sp @ cg / tot) if tot > 0 else x[t]; pin = sp / tot if tot > 0 else prof(x[t], sig_in)
        else:
            xt = x[t]; sp = None; pin = prof(xt, sig_in)
        s2 = (nu0 * S + SS) / (nu0 + c); v = s2 * (1 + 1 / np.maximum(c, 1e-9)); df = nu0 + c
        L = np.zeros(K)
        if live.any():
            if lik == "synaptic":
                fr = (c / (c + nu0))[:, None]
                broad = np.array([prof(mk, math.sqrt(S + sig_in ** 2)) for mk in m])
                Weff = fr * W + (1 - fr) * broad
                spv = sp if sp is not None else in_spikes * prof(xt, sig_in); tv = spv.sum()
                L[live] = ((Weff @ spv) / tv / dc)[live]
            elif lik == "bump":                                # smooth synaptic bump: centre = unit mean, width = own predictive spread
                spv = sp if sp is not None else in_spikes * prof(xt, sig_in); tv = spv.sum()
                Wb = np.array([prof(mk, math.sqrt(max(vk - sig_in ** 2, 1.))) for mk, vk in zip(m, v)])
                L[live] = ((Wb @ spv) / tv / dc)[live]
            elif lik == "gauss": L[live] = np.exp(-.5 * (xt - m[live]) ** 2 / v[live]) / np.sqrt(2 * math.pi * v[live])
            else: L[live] = np.exp(lt(xt, m[live], v[live], df[live]))
        Hu = hs * H
        stay = (1 - Hu) * w * L; fresh = Hu * U * w.sum()
        Z = stay.sum() + fresh + 1e-300
        wpost = stay / Z; pc = fresh / Z
        if post == "spikes":                                  # posterior read out from spike counts
            spk = rng.poisson(Ns * np.append(wpost, pc)); tot_s = spk.sum()
            sh = (spk + alpha * np.append(live, True)) / (tot_s + alpha * (live.sum() + 1))
            wpost, pc = sh[:K], sh[K]
        # noise learner (posterior-weighted residuals)
        e2 = float((wpost * (xt - m) ** 2).sum()); ws = float(wpost.sum())
        A = (1 - eta) * A + e2; Bn = (1 - eta) * Bn + ws
        if ws > 1e-6: Sl = (1 - eta) * Sl + eta * e2 / ws
        # unit learning: run-length semantics (every live unit) or posterior-scaled
        gk = np.where(live, 1., 0.) if gain == "all" else wpost / max(wpost.max(), 1e-12) * live
        cn = c + gk; k = np.where(cn > 0, gk / np.maximum(cn, 1e-9), 0.)
        d = xt - m; SS = SS + gk * d * d * (c / np.maximum(cn, 1e-9)); m = m + k * d; c = cn
        W = W + k[:, None] * (pin[None, :] - W)
        w = wpost.copy()
        # local recruitment (M4): excitability = -log own weight, noisy WTA through shared inhibition
        ex = np.where(live, -np.log(np.maximum(w, 1e-300)), 1e300)
        if T > 0 and live.all():
            z = (ex - ex.max()) / T; p = np.exp(z); p /= p.sum(); j = int(rng.choice(K, p=p))
        else: j = int(np.argmax(ex))
        w[j] = pc; m[j] = xt; c[j] = 1.; SS[j] = 0.; W[j] = pin
        w /= w.sum(); Hl += (pc - Hl) / htau
    return P
