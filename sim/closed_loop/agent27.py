"""E2 (agent27): E1 with a CONTINUOUS inference circuit (cont=True, lif2.c).
  The LIF circuit is no longer re-initialized each outcome: membranes, background conductances, synaptic and interneuron traces carry
  over. Each trial first runs T_gap ms with no outcome input, then the outcome window. A recruited unit's population is re-initialized.
  prior="activity": the units' tonic bias no longer contains log(prior weight). Whatever prior the circuit has comes from ongoing
  activity carried across the gap, sustained by within-population self-excitation J_EE (lif.c param, now used).
  prior="exc": the prior lives in each population's intrinsic excitability, set locally from its own spike share last trial,
  stored with E1's limits: excitability range [exc_lo, 0] in log units, quantized to 2^bits levels, multiplicative noise noise_p
  (stochastic rounding as in store()). Excitability moves toward the target with rate exc_rate (1 = full reset each trial).
  prior="bias": E1's log-prior bias kept (control for the continuity alone). The fresh population keeps its hazard bias (that is the
  neuromodulator organ's broadcast).

E1 (agent26): D1 with each unit's memory held in SYNAPSES and EXCITABILITY instead of stored numbers (mem="syn").
  Running mean:  each unit's synaptic field Qm (one weight per input neuron) learns by Hebbian averaging of the input spike pattern:
                 Qm <- (1-u) Qm + u * pattern. Its centroid (read by the downstream population-vector decoder) is the running mean.
  Spread:        second moment of the same field minus the input's own tuning width (sig_in^2 + grid^2/12).
  Learning rate: per-unit synaptic uncertainty u (Bayesian synapse): u <- u/(1+u) after each outcome (u = 1/count), floor u_min;
                 recruitment resets u = 1 and imprints Qm from the outcome (one-shot, BTSP-like).
  Prior weight:  intrinsic excitability (log of last spike share; unchanged).
  Realistic synaptic limits: plasticity noise (each synapse's update scaled by 1 + noise_p * N(0,1)), finite resolution (2^bits levels per
  weight with stochastic rounding: discrete synaptic states), uncertainty floor u_min. With noise_p = 0, bits = 0, u_min = 0 this
  reproduces D1 up to the spread approximation.
D1 (agent25): C2 with the neuromodulator memory as CONTINUOUS millisecond LIF bistable pools (nm="pools", nmpool.c).
  Each memory = P pools x 40 LIF neurons with saturating slow (NMDA-like, 100 ms) self-excitation -> each pool stably up (~45 Hz) or
  down (~0 Hz); state (V, refractory, slow traces) persists across trials. Stored value = fraction of pools up (Koulakov-style robust
  integrator: no drift over 300 trials even with 5% mistuning in feasibility tests). Each trial = 600 ms of activity.
  Input = brief pulses aimed at random pools: excitatory pulses flip a down pool up, long inhibitory pulses flip an up pool down
  (P(flip) ~ 1 per pulse). Counts: up ~ Poisson(lam*x), down ~ Poisson(lam*(1-x)) -> E[change in fraction] = (lam/P)(x - f): a leaky
  average of x with rate lam/P.
    hazard memory: x = pc/Hmax, lam = P/htau.
    noise memory:  x = frac(log(e2/ws) + 1.27) on [log Smin, log Smax], lam = P*eta. (+1.27 = E[-log chi2_1], so the average of
                   log squared errors is unbiased for Gaussian noise; an assumption.)
  Broadcast = which pools are firing: receivers read the fraction of active pools, smoothed over tau_r trials.

C2 (agent24): C1 + a SPIKING neuromodulator organ (nm="int"). See the C2 block at the end of this docstring.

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
import math, numpy as np, ctypes as _ct, os as _os, subprocess as _sp
from sim1 import R
from agent19 import lif_counts, LIF0, _KEYS
import ctypes as _c2, os as _o2, subprocess as _s2
_D2 = _o2.path.dirname(_o2.path.abspath(__file__)); _SO2 = _o2.path.join(_D2, "lif2.so")
if not _o2.path.exists(_SO2) or _o2.path.getmtime(_SO2) < _o2.path.getmtime(_o2.path.join(_D2, "lif2.c")):
    _s2.check_call(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", _SO2, _o2.path.join(_D2, "lif2.c"), "-lm"])
_l2 = _c2.CDLL(_SO2); _Pd2 = _c2.POINTER(_c2.c_double); _Pi2 = _c2.POINTER(_c2.c_int)
_l2.lif_cont.argtypes = [_c2.c_int, _c2.c_int, _Pd2, _Pd2, _Pd2, _Pd2, _c2.c_uint64, _Pd2] + [_Pd2, _Pd2, _Pd2, _Pi2, _Pi2, _Pd2, _Pd2, _Pd2, _Pi2]
class _Circuit:
    """Persistent LIF circuit state for lif2.c."""
    def __init__(self, K1, lifp, T_gap):
        ne, ni = int(lifp["ne"]), int(lifp["ni"]); self.K1 = K1
        self.prm = np.array([lifp[k] for k in _KEYS] + [T_gap], float)
        self.V = np.zeros(K1 * ne); self.Vi = np.random.default_rng(7).uniform(0, .5, max(ni, 1)); self.og = np.zeros(K1 * ne)
        self.ref = np.zeros(K1 * ne, np.int32); self.refi = np.zeros(max(ni, 1), np.int32); self.s = np.zeros(K1); self.ee = np.zeros(K1)
        self.g2 = np.zeros(2); self.reset = np.ones(K1, np.int32)
    def run(self, cnt_in, lr, bias, seed):
        P = lambda a: a.ctypes.data_as(_Pd2); out = np.zeros(self.K1 + 1)
        cnt_in = np.ascontiguousarray(cnt_in, float); lr = np.ascontiguousarray(lr, float); bias = np.ascontiguousarray(bias, float)
        _l2.lif_cont(self.K1, len(cnt_in), P(cnt_in), P(lr), P(bias), P(self.prm), _c2.c_uint64(int(seed)), P(out), P(self.V), P(self.Vi), P(self.og),
                     self.ref.ctypes.data_as(_Pi2), self.refi.ctypes.data_as(_Pi2), P(self.s), P(self.ee), P(self.g2), self.reset.ctypes.data_as(_Pi2))
        self.reset[:] = 0; return out[:-1], out[-1]

_D = _os.path.dirname(_os.path.abspath(__file__)); _SO = _os.path.join(_D, "nmpool.so")
if not _os.path.exists(_SO) or _os.path.getmtime(_SO) < _os.path.getmtime(_os.path.join(_D, "nmpool.c")):
    _sp.check_call(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", _SO, _os.path.join(_D, "nmpool.c"), "-lm"])
_pl = _ct.CDLL(_SO); _Pd = _ct.POINTER(_ct.c_double); _Pi = _ct.POINTER(_ct.c_int)
_pl.nm_pools.argtypes = [_ct.c_int, _ct.c_int, _Pd, _Pi, _Pd, _ct.c_int, _ct.c_int, _Pd, _ct.c_uint64, _Pd]
POOL_PRM = dict(tm=20., ts=100., J=115., b0=.40, bsp=.05, sg=.12, Au=2., Ad=4., pw=50, tin=300, tr=2, Ks=.01, pwd=300)
class _Pools:
    """One bistable-pool memory; state persists across calls (continuous)."""
    def __init__(self, P, n, T, f0, mis, rng):
        p = POOL_PRM; self.P, self.n = P, n
        self.prm = np.array([T, p["tm"], p["ts"], p["J"], p["b0"], p["bsp"], p["sg"], p["Au"], p["Ad"], p["pw"], p["tin"], p["tr"], mis, p["Ks"], p["pwd"]], float)
        self.V = rng.uniform(0, .5, P * n); self.ref = np.zeros(P * n, np.int32); self.sp = np.zeros(P)
        self.sp[rng.choice(P, int(round(f0 * P)), replace=False)] = .04; self.rng = rng; self.T = T
    def step(self, nu, nd):
        out = np.zeros(self.P)
        _pl.nm_pools(self.P, self.n, self.V.ctypes.data_as(_Pd), self.ref.ctypes.data_as(_Pi), self.sp.ctypes.data_as(_Pd), int(nu), int(nd),
                     self.prm.ctypes.data_as(_Pd), _ct.c_uint64(int(self.rng.integers(1 << 62))), out.ctypes.data_as(_Pd))
        return float((out / self.n / (self.T / 1000.) > 5.).mean())     # fraction of pools firing (> 5 Hz)

def run_bank9(x, K=5, nu0=10., hs=.7, h0=.05, htau=300., eta=.02, s0=R / 20., T=.3, seed=0, Ni=100, sig_in=3., in_spikes=200., alpha=.5,
              lif=None, syn="set", a2=.5, b1=0., qmin=1e-30, nm="ab", n_nm=50, rmax=10., tau_r=1., Hmax=.3, Smin=4., Smax=8100.,
              rec="rule", vig=0., n_int=500, r_int=8., T_int=1., eps=0., P_pool=100, n_pool=40, T_pool=600, mis=0., cJ=1.27, mem="num", noise_p=0., bits=0, u_min=0., qmax=.2, cont=False, T_gap=0., prior="bias", exc_lo=-9.2, exc_rate=1., bus=None, log=None):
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
    circ = None; ex = np.zeros(K); erng = np.random.default_rng(int(seed) + 99173)
    Qm = np.full((K, Ni), 1. / Ni); u = np.zeros(K); vin = sig_in ** 2 + (cg[1] - cg[0]) ** 2 / 12.; mrng = np.random.default_rng(seed + 61)
    def store(q):                                               # finite synaptic resolution, stochastic rounding (discrete states)
        if bits <= 0: return q / q.sum()
        st = qmax / (2 ** bits); z = q / st; fl = np.floor(z); z = fl + (mrng.random(len(q)) < (z - fl))
        z = np.minimum(z, 2 ** bits) * st; return z / z.sum() if z.sum() > 0 else q / q.sum()
    def synread():                                              # unit state read from synapses (mem="syn")
        live_ = u > 0; mm = Qm @ cg; cc = np.where(live_, 1. / np.maximum(u, 1e-12), 0.)
        vq = np.array([Qm[k] @ (cg - mm[k]) ** 2 for k in range(K)]); ss = cc * np.maximum(vq - vin, 0.)
        return np.where(live_, mm, R / 2.), cc, np.where(live_, ss, 0.)
    # NM organ state (true internal values) and what HARE has received (after decoding + receiver smoothing)
    A, Bn = s0 * s0, 1.; S_nm = s0 * s0; H_nm = h0; S_rx = s0 * s0; H_rx = h0
    LS0, LR = math.log(Smin), math.log(Smax) - math.log(Smin)
    rH = h0 / Hmax; rS = (math.log(s0 * s0) - LS0) / LR; capI = n_int * r_int * T_int    # integrator rates as fractions of r_int
    if nm == "pools":
        prng = np.random.default_rng(seed + 51)
        poolH = _Pools(P_pool, n_pool, T_pool, h0 / Hmax, mis, prng); poolS = _Pools(P_pool, n_pool, T_pool, rS, mis, prng)
        lamH, lamS = P_pool / htau, P_pool * eta; fH, fS = h0 / Hmax, rS
    for t in range(n):
        S = S_rx; Hz = H_rx                                  # HARE uses only what arrived on the bus
        if mem == "syn": m, c, SS = synread()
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
            if prior == "exc":
                tgt = min(max(math.log(max(w[k], 1e-300)), exc_lo), 0.) * (1 + noise_p * erng.standard_normal())
                ex[k] += exc_rate * (tgt - ex[k]); lv = (2 ** (bits or 16) - 1); q = ex[k] / exc_lo * lv
                fl = math.floor(q); q = fl + (erng.random() < q - fl); ex[k] = min(max(q / lv, 0.), 1.) * exc_lo
                pb = ex[k]
            else: pb = math.log(max(w[k], 1e-300)) if prior == "bias" else 0.
            bias[k] = pb + math.log(1 - Hu) + sig_in ** 2 / (2 * Vk)
        bias[K] = math.log(Hu)
        if cont:
            if circ is None: circ = _Circuit(K + 1, lifp, T_gap)
            cnt, nI = circ.run(sp, lr, bias, lrng.integers(1 << 62))
        else: cnt, nI = lif_counts(sp, lr, bias, lifp, lrng.integers(1 << 62))
        sh = (cnt + alpha * np.append(live, True)) / (cnt.sum() + alpha * (live.sum() + 1))
        wpost, pc = sh[:K], sh[K]
        e2 = float((wpost * (xt - m) ** 2).sum()); ws = float(wpost.sum())
        # ---- bus: HARE -> NM ----
        if nm == "ab":
            A = (1 - eta) * A + e2; Bn = (1 - eta) * Bn + ws; S_nm = A / Bn; H_nm += (pc - H_nm) / htau
        elif nm == "pools":
            xH = min(max(pc / Hmax, 0.), 1.)
            fH = poolH.step(nrng.poisson(lamH * xH), nrng.poisson(lamH * (1 - xH)))
            if ws > 1e-3 and e2 > 0:
                xS = min(max((math.log(e2 / ws) + cJ - LS0) / LR, 0.), 1.)
                fS = poolS.step(nrng.poisson(lamS * xS), nrng.poisson(lamS * (1 - xS)))
            else: fS = poolS.step(0, 0)
            hr, sr = fH, fS; H_nm, S_nm = fH * Hmax, math.exp(LS0 + fS * LR)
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
        elif nm in ("int", "pools"):                          # broadcast = the memories' own spikes (this trial)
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
        if mem == "syn":                                         # Hebbian synaptic averaging with Bayesian-synapse learning rate
            for k in np.flatnonzero(live):
                un = max(u[k] / (1 + u[k]), u_min); dep = pin * (1 + noise_p * mrng.standard_normal(Ni)) if noise_p > 0 else pin
                Qm[k] = store(np.maximum((1 - un) * Qm[k] + un * np.maximum(dep, 0.), 0.)); u[k] = un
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
        if mem == "syn": Qm[j] = store(pin.copy()); u[j] = 1.
        if cont and circ is not None: circ.reset[j] = 1
        ex[j] = min(max(math.log(max(pc, 1e-300)), exc_lo), 0.)
        if syn == "learned": Q[j] = spread(pin, a2 * 2 * S)
        w /= w.sum()
    return P
