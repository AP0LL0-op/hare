"""B3.1: agent20 (B3, learned synapses) + mechanisms that keep each unit's learned field single-peaked (proposal: m5i-b31-proposal.md).

Base (= B3 frozen): Q[k] <- (1 - 1/c) Q[k] + (1/c) D, D = input-spike pattern spread with variance a2*2S/c; imprint on recruitment.
Neighbourhood comes from the INPUT MAP (organ interface): `inmap` gives squared distances between input neurons (1-D position here;
for unordered inputs it could be a co-activity distance). All mechanisms below only use neighbours on that map.

H  heterosynaptic surround (Agnes & Vogels 2024; heterosynaptic LTD next to LTP): synapses in a ring around the newly potentiated ones
   are depressed multiplicatively, in proportion to the local potentiation:  Q <- Q * (1 - h * rho * ring/max(ring)),
   ring = (G_outer - G_inner) @ D clipped >= 0, inner width sqrt(S), outer width r_out*sqrt(S). Then renormalized.
W  weight-dependent potentiation (BTSP-like, Milstein et al. 2021: weak inputs potentiate, strong depress): the deposit is scaled by
   (1 - Q/(wcap*max Q)) before the update, so already-strong synapses (an early lump) grow less.
Dd dendritic settling at use: Qe = normalize(Q * (K @ Q)^beta), K Gaussian of width kd*sqrt(S) on the input map (local excitation +
   shared normalization on the dendrite) -> weight shifts toward the field's dominant mode, side lumps shrink.
bus: if a dict is passed, the change signal (fresh-population share) is published every trial as bus["D"] (Arche bus channel).
Everything else = agent20 / B3."""
import math, numpy as np
from sim1 import R
from agent19 import lif_counts, LIF0

def line_map(Ni):
    cg = np.linspace(0, R, Ni); return cg, (cg[:, None] - cg[None, :]) ** 2

def run_bank31(x, K=5, nu0=10., hs=.7, h0=.05, htau=300., eta=.02, s0=R / 20., T=.3, seed=0, Ni=100, sig_in=3., in_spikes=200., alpha=.5,
               lif=None, a2=.5, qmin=1e-30, H=0., r_out=3., W=0., wcap=1.5, Dd=0., kd=2., bus=None, log=None):
    lifp = dict(LIF0, **(lif or {})); lifp["n_expected"] = in_spikes
    n = len(x); P = np.empty(n); rng = np.random.default_rng(seed); srng = np.random.default_rng(seed + 11); lrng = np.random.default_rng(seed + 23)
    cg, D2 = line_map(Ni)
    prof = lambda mu, sd: (lambda p: p / p.sum() if p.sum() > 1e-300 else np.full(Ni, 1e-300))(np.exp(-.5 * ((cg - mu) / sd) ** 2))
    cache = {}
    def gk(v2):                                    # Gaussian kernel on the input map; cached on a 1%-log grid of the variance (speed only)
        key = int(round(math.log(max(v2, 1e-6)) * 100))
        if key not in cache:
            Km = np.exp(-.5 * D2 / math.exp(key / 100)); cache[key] = Km / Km.sum(0, keepdims=True)
        return cache[key]
    def spread(p, v2):
        if v2 < 1e-6: return p.copy()
        d = gk(v2) @ p; return d / d.sum()
    m = np.full(K, R / 2.); c = np.zeros(K); SS = np.zeros(K); w = np.zeros(K); w[0] = 1.; Q = np.full((K, Ni), 1. / Ni)
    A, Bn = s0 * s0, 1.; Hl = h0
    for t in range(n):
        S = A / Bn; Hz = Hl
        P[t] = float(w @ m) if c.max() > 0 else R / 2.
        live = c > 0
        sp = srng.poisson(in_spikes * prof(x[t], sig_in)).astype(float); tot = sp.sum()
        xt = float(sp @ cg / tot) if tot > 0 else x[t]
        pin = sp / tot if tot > 0 else prof(x[t], sig_in)
        Hu = hs * Hz
        if Dd > 0: Kd = gk(kd * kd * S)
        lr = np.zeros((K + 1, Ni)); bias = np.full(K + 1, -1e9)
        for k in np.flatnonzero(live):
            Qe = Q[k]
            if Dd > 0: Qe = Qe * (Kd @ Qe) ** Dd; Qe = Qe / Qe.sum()
            lr[k] = np.log(np.maximum(Qe, qmin / Ni) * Ni)
            mq = Qe @ cg; Vk = max(float(Qe @ (cg - mq) ** 2), 1.)
            bias[k] = math.log(max(w[k], 1e-300)) + math.log(1 - Hu) + sig_in ** 2 / (2 * Vk)
        bias[K] = math.log(Hu)
        cnt, nI = lif_counts(sp, lr, bias, lifp, lrng.integers(1 << 62))
        sh = (cnt + alpha * np.append(live, True)) / (cnt.sum() + alpha * (live.sum() + 1))
        wpost, pc = sh[:K], sh[K]
        if bus is not None: bus.setdefault("D", []).append(float(pc))
        if log is not None: log.append(dict(t=t, Q=Q.copy(), m=m.copy(), live=live.copy(), sh=sh))
        e2 = float((wpost * (xt - m) ** 2).sum()); ws = float(wpost.sum())
        A = (1 - eta) * A + e2; Bn = (1 - eta) * Bn + ws
        g = np.where(live, 1., 0.)
        cn = c + g; k_ = np.where(cn > 0, g / np.maximum(cn, 1e-9), 0.)
        d = xt - m; SS = SS + g * d * d * (c / np.maximum(cn, 1e-9)); m = m + k_ * d
        if H > 0: Kin, Kout = gk(S), gk(r_out * r_out * S)
        for k in np.flatnonzero(live):                                           # plasticity, every live unit
            rho = 1 / cn[k]; Dk = spread(pin, a2 * 2 * S / cn[k])
            if W > 0: Dk = Dk * np.maximum(1 - Q[k] / (wcap * Q[k].max()), 0.) ** W; Dk = Dk / max(Dk.sum(), 1e-300)
            q = (1 - rho) * Q[k] + rho * Dk
            if H > 0:
                ring = np.maximum(Kout @ Dk / Kout.diagonal().max() - Kin @ Dk / Kin.diagonal().max(), 0.)
                if ring.max() > 0: q = q * (1 - min(H * rho, .95) * ring / ring.max())
            Q[k] = q / q.sum()
        c = cn
        w = wpost.copy()
        ex = np.where(live, -np.log(np.maximum(w, 1e-300)), 1e300)
        if T > 0 and live.all():
            z = (ex - ex.max()) / T; p = np.exp(z); p /= p.sum(); j = int(rng.choice(K, p=p))
        else: j = int(np.argmax(ex))
        w[j] = pc; m[j] = xt; c[j] = 1.; SS[j] = 0.
        Q[j] = spread(pin, a2 * 2 * S)
        w /= w.sum(); Hl += (pc - Hl) / htau
    return P
