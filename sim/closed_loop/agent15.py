import math, numpy as np
from scipy.special import gammaln
from sim1 import R, U
from agent13 import lt

def run_bank_neural(x, K=5, nu0=5., ncap=1e9, outlier=True, h0=.05, c0=20., o0=.02, eta=.02, s0=R / 20., noise_fast=0., hs=1., beta=1., T=0., seed=0, lik="t", hazard="count", htau=200., eps=0., log=False):
    n = len(x); P = np.empty(n)
    rng = np.random.default_rng(seed); ex = np.zeros(K); nmis = 0; Hl = h0; nrng = np.random.default_rng(seed + 7)
    m = np.full(K, R / 2.); c = np.zeros(K); SS = np.zeros(K); w = np.zeros(K); w[0] = 1.
    A, Bn = s0 * s0, 1.; Af, Bf = s0 * s0, 1.; cm = 0.; om = 0.; LOG = []
    for t in range(n):
        S = A / Bn
        if noise_fast: S = max(S, Af / Bf)                  # fast/slow noise: a noise rise is used at once (H3)
        if hazard == "leaky": H = Hl
        else: H = (cm + h0 * c0) / (t + c0)
        _o0 = 0; o = (om + o0 * c0) / (t + c0) if outlier else 0.
        P[t] = float(w @ m) if c.max() > 0 else R / 2.
        live = c > 0
        s2 = (nu0 * S + SS) / (nu0 + c); v = s2 * (1 + 1 / np.maximum(c, 1e-9)); df = nu0 + c
        L = np.zeros(K)
        if live.any():
            if lik == "gauss": L[live] = np.exp(-.5 * (x[t] - m[live]) ** 2 / v[live]) / np.sqrt(2 * math.pi * v[live])
            else: L[live] = np.exp(lt(x[t], m[live], v[live], df[live]))
        Lm = (1 - o) * L + o * U                             # each unit: signal-or-outlier
        Hu = hs * H
        stay = (1 - Hu) * w * Lm; fresh = Hu * U * w.sum()
        Z = stay.sum() + fresh + 1e-300
        g = np.where(Lm > 0, (1 - o) * L / np.maximum(Lm, 1e-300), 0.)   # per-unit belief that x is signal
        pc = fresh / Z; pout = float((stay * (1 - g)).sum() / Z)
        # global noise learner: posterior-weighted residuals of the units that explain x as signal
        wsig = stay * g / Z; e2 = float((wsig * (x[t] - m) ** 2).sum()); ws = float(wsig.sum())
        A = (1 - eta) * A + e2; Bn = (1 - eta) * Bn + ws
        Af = .8 * Af + e2; Bf = .8 * Bf + ws
        # unit updates (each unit uses only its own state + x + its gain g)
        w = stay / Z
        cn = np.minimum(c + g, ncap); k = np.where(cn > 0, g / np.maximum(cn, 1e-9), 0.)
        d = x[t] - m; SS = SS * np.where(c >= ncap, 1 - 1 / ncap, 1.) + g * d * d * (c / np.maximum(cn, 1e-9)); m = m + k * d; c = cn
        # recycle the weakest unit as the fresh-change unit
        # local recruitment: excitability from each unit's own weight history; shared-inhibition WTA (noisy if T>0)
        ex = (1 - beta) * ex + beta * (-np.log(np.maximum(w, 1e-300)))
        ex = np.where(live, ex, 1e300)                      # never-used units are maximally excitable
        if T > 0 and live.all():
            z = (ex - ex.max()) / T; p = np.exp(z); p /= p.sum(); j = int(rng.choice(K, p=p))
        else: j = int(np.argmax(ex))
        nmis += j != int(np.argmin(np.where(live, w, -1.)))
        w[j] = pc; m[j] = x[t]; c[j] = 1.; SS[j] = 0.; ex[j] = 0.
        if eps > 0:                                         # neural noise on stored rate-coded values
            m = np.clip(m + eps * np.sqrt(S) * nrng.normal(size=K), 0, R); w = w * np.exp(eps * nrng.normal(size=K))
        w /= w.sum(); cm += pc; om += pout; Hl += (pc - Hl) / htau
        if log: LOG.append((H, o, math.sqrt(S), pc, pout))
    return (P, np.array(LOG), nmis / n) if log else P
