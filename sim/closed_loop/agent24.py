"""C2 (agent24): C1 + a SPIKING neuromodulator organ (nm="int"). See the C2 block at the end of this docstring.

C1 (agent23): B4 + recruitment through the circuit (ART-style reset). See bottom of this docstring.

B4: HARE (B2.1 circuit) + a separate neuromodulator organ (NM) on the bus that learns the noise level and the change rate.

Arche layout: HARE publishes its per-trial signals on the bus; NM listens, keeps the slow estimates, and broadcasts them back.
  HARE -> bus:  "pc"   change signal = fresh-population spike share (from the LIF window)
                "rel"  relative surprise = sum_k share_k * (x - m_k)^2 / S_received   (error divided by the broadcast noise level:
                       divisive normalization), plus "ws" = total unit share
  NM state (NE-like hazard, ACh-like expected noise, after Yu & Dayan 2005):
                H <- H + (pc - H)/htau
                S <- S * (1 + eta_s * (rel - ws))   (multiplicative form of the leaky ratio estimator A/B; same fixed point)
  NM -> bus:    "H" and "S" broadcast to every organ/synapse.
nm="exact":  messages are real numbers. With the multiplicative S update this is NOT identical to B2.1's A/B estimator; nm="ab" keeps
             B2.1's A/B estimator inside the NM organ (control: must reproduce B2.1 exactly with syn="set").
nm="spike":  every message is a Poisson spike count from a small population (n_nm neurons, max rate rmax Hz, window Tw):
             pc stays the LIF fresh-population share (already spikes); rel is sent by an error population with rate rmax*rel/(rel+1)
             (saturating; decoded by inverting); H is broadcast linearly on [0, Hmax]; S log-coded on [Smin, Smax]. Receivers smooth what
             they decode with a synaptic trace of tau_r trials (tau_r = 1: no smoothing).
syn="set":     B2.1 synapses (bump from the unit's mean and spread, spread shrunk toward the broadcast S).
syn="learned": B3 learned synapses (deposit spread a2*2S/c) read at use with an extra spread b1*S_broadcast (width floor tied to the
               noise broadcast; ACh-gated dendritic spread). b1 = 0 -> exactly B3.
"""
import math, numpy as np
from sim1 import R
from agent19 import lif_counts, LIF0

def run_bank6(x, K=5, nu0=10., hs=.7, h0=.05, htau=300., eta=.02, s0=R / 20., T=.3, seed=0, Ni=100, sig_in=3., in_spikes=200., alpha=.5,
              lif=None, syn="set", a2=.5, b1=0., qmin=1e-30, nm="ab", n_nm=50, rmax=10., tau_r=1., Hmax=.3, Smin=4., Smax=8100.,
              rec="rule", vig=0., n_int=500, r_int=8., T_int=1., eps=0., bus=None, log=None):
    lifp = dict(LIF0, **(lif or {})); lifp["n_expected"] = in_spikes; Tw = lifp["Tw"] / 1000.
    n = len(x); P = np.empty(n); rng = np.random.default_rng(seed); srng = np.random.default_rng(seed + 11); lrng = np.random.default_rng(seed + 23)
    nrng = np.random.default_rng(seed + 37)
    cg = np.linspace(0, R, Ni); D2 = (cg[:, None] - cg[None, :]) ** 2
    prof = lambda mu, sd: (lambda p: p / p.sum() if p.sum() > 1e-300 else np.full(Ni, 1e-300))(np.exp(-.5 * ((cg - mu) / sd) ** 2))
    cache = {}
    def gk(v2):
        key = int(round(math.log(max(v2, 1e-6)) * 100))
        if key not in cache:
            Km = np.exp(-.5 * D2 / math.exp(key / 100)); cache[key] = Km / Km.sum(0, keepdims=True)
        return cache[key]
    def spread(p, v2):
        if v2 < 1e-6: return p.copy()
        d = gk(v2) @ p; return d / d.sum()
    cap = n_nm * rmax * Tw                                   # max spike count of a message population per window
    def send(frac):                                          # frac in [0, 1] -> decoded frac (Poisson count)
        return nrng.poisson(cap * min(max(frac, 0.), 1.)) / cap
    m = np.full(K, R / 2.); c = np.zeros(K); SS = np.zeros(K); w = np.zeros(K); w[0] = 1.; Q = np.full((K, Ni), 1. / Ni)
    # NM organ state (true internal values) and what HARE has received (after decoding + receiver smoothing)
    A, Bn = s0 * s0, 1.; S_nm = s0 * s0; H_nm = h0; S_rx = s0 * s0; H_rx = h0
    LS0, LR = math.log(Smin), math.log(Smax) - math.log(Smin)
    rH = h0 / Hmax; rS = (math.log(s0 * s0) - LS0) / LR; capI = n_int * r_int * T_int    # integrator rates as fractions of r_int
    for t in range(n):
        S = S_rx; Hz = H_rx                                  # HARE uses only what arrived on the bus
        P[t] = float(w @ m) if c.max() > 0 else R / 2.
        live = c > 0
        sp = srng.poisson(in_spikes * prof(x[t], sig_in)).astype(float); tot = sp.sum()
        xt = float(sp @ cg / tot) if tot > 0 else x[t]
        pin = sp / tot if tot > 0 else prof(x[t], sig_in)
        s2 = (nu0 * S + SS) / (nu0 + c); v = s2 * (1 + 1 / np.maximum(c, 1e-9))
        Hu = hs * Hz
        lr = np.zeros((K + 1, Ni)); bias = np.full(K + 1, -1e9)
        for k in np.flatnonzero(live):
            if syn == "set":
                Qe = prof(m[k], math.sqrt(v[k])); Vk = v[k]
            else:
                Qe = spread(Q[k], b1 * S) if b1 > 0 else Q[k]
                mq = Qe @ cg; Vk = max(float(Qe @ (cg - mq) ** 2), 1.)
            lr[k] = np.log(np.maximum(Qe, qmin / Ni) * Ni)
            bias[k] = math.log(max(w[k], 1e-300)) + math.log(1 - Hu) + sig_in ** 2 / (2 * Vk)
        bias[K] = math.log(Hu)
        cnt, nI = lif_counts(sp, lr, bias, lifp, lrng.integers(1 << 62))
        sh = (cnt + alpha * np.append(live, True)) / (cnt.sum() + alpha * (live.sum() + 1))
        wpost, pc = sh[:K], sh[K]
        e2 = float((wpost * (xt - m) ** 2).sum()); ws = float(wpost.sum())
        # ---- bus: HARE -> NM ----
        if nm == "ab":
            A = (1 - eta) * A + e2; Bn = (1 - eta) * Bn + ws; S_nm = A / Bn; H_nm += (pc - H_nm) / htau
        elif nm == "int":
            rel = e2 / S
            f = send(rel / (rel + 1.)); rel = f / max(1. - f, 1. / cap)                # error population (spike-coded)
            hr = nrng.poisson(capI * rH) / capI; sr = nrng.poisson(capI * rS) / capI     # each integrator reads its own spikes
            rH = min(max((1 + eps) * ((1 - 1 / htau) * hr + (pc / Hmax) / htau), 0.), 1.)
            rS = min(max((1 + eps) * sr + eta * (rel - ws) / LR, 0.), 1.)
            H_nm, S_nm = rH * Hmax, math.exp(LS0 + rS * LR)
        else:
            rel = e2 / S
            if nm == "spike":
                f = send(rel / (rel + 1.)); rel = f / max(1. - f, 1. / cap)          # saturating code, inverted at the receiver
            S_nm = min(max(S_nm * (1 + eta * (rel - ws)), Smin), Smax); H_nm += (pc - H_nm) / htau
        # ---- bus: NM -> everyone ----
        if nm == "spike":
            Hd = send(H_nm / Hmax) * Hmax
            Sd = math.exp(math.log(Smin) + send((math.log(S_nm) - math.log(Smin)) / (math.log(Smax) - math.log(Smin))) * (math.log(Smax) - math.log(Smin)))
            Hd = max(Hd, 1e-3)
            H_rx += (Hd - H_rx) / tau_r; S_rx = math.exp(math.log(S_rx) + (math.log(Sd) - math.log(S_rx)) / tau_r)
        elif nm == "int":                                    # broadcast = the integrators' own spikes (this trial's counts)
            Hd = max(hr * Hmax, 1e-3); Sd = math.exp(LS0 + max(sr, 1e-6) * LR)
            H_rx += (Hd - H_rx) / tau_r; S_rx = math.exp(math.log(S_rx) + (math.log(Sd) - math.log(S_rx)) / tau_r)
        else:
            H_rx, S_rx = H_nm, S_nm
        if bus is not None:
            for kk, vv in (("pc", pc), ("H", H_rx), ("S", S_rx)): bus.setdefault(kk, []).append(float(vv))
        if log is not None: log.append(dict(t=t, H_nm=H_nm, S_nm=S_nm, H_rx=H_rx, S_rx=S_rx, pc=pc))
        # ---- HARE local learning (unchanged) ----
        g = np.where(live, 1., 0.)
        cn = c + g; k_ = np.where(cn > 0, g / np.maximum(cn, 1e-9), 0.)
        d = xt - m; SS = SS + g * d * d * (c / np.maximum(cn, 1e-9)); m = m + k_ * d
        if syn == "learned":
            for k in np.flatnonzero(live):
                Q[k] = (1 - 1 / cn[k]) * Q[k] + (1 / cn[k]) * spread(pin, a2 * 2 * S / cn[k])
        c = cn
        w = wpost.copy()
        if pc < vig and live.any():                          # below vigilance: no reset, fresh share dropped
            w /= w.sum(); continue
        if rec == "spikes":
            ck = np.where(live, cnt[:K], -1.)                    # dead populations first (no neurons, never fire)
            cand = np.flatnonzero(ck == (ck.min() if (~live).any() else cnt[:K].min()))
            j = int(rng.choice(cand))
        else:
            ex = np.where(live, -np.log(np.maximum(w, 1e-300)), 1e300)
            if T > 0 and live.all():
                z = (ex - ex.max()) / T; p = np.exp(z); p /= p.sum(); j = int(rng.choice(K, p=p))
            else: j = int(np.argmax(ex))
        w[j] = pc; m[j] = xt; c[j] = 1.; SS[j] = 0.
        if syn == "learned": Q[j] = spread(pin, a2 * 2 * S)
        w /= w.sum()
    return P
