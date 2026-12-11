"""B2: agent18's spiking bank (B1.3) with the posterior computed by millisecond LIF dynamics instead of an exact softmax + Poisson sample.

post="lif": each trial runs a Tw-ms window (lif.c). K unit populations + 1 fresh-change population of LIF neurons compete through a
shared pool of LIF inhibitory interneurons. Synapses from the input neurons to unit k are log-weights of a Gaussian bump (centre =
unit mean, width = own predictive spread sqrt(v_k)), relative to uniform, so the steady synaptic current is the unit's
log-likelihood ratio. Tonic bias = log prior weight + log(1-hazard) (+ optional own-width correction). Fresh population: bias
log hazard, no tuned synapses. Posterior shares = spike counts (+ alpha baseline). Everything else is agent18 unchanged.
post="exact"/"spikes" with lik="bump" reproduce agent18 exactly (same code path)."""
import math, ctypes, os, subprocess, numpy as np
from sim1 import R, U
from agent13 import lt

_D = os.path.dirname(os.path.abspath(__file__)); _SO = os.path.join(_D, "lif.so")
if not os.path.exists(_SO) or os.path.getmtime(_SO) < os.path.getmtime(os.path.join(_D, "lif.c")):
    subprocess.check_call(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", _SO, os.path.join(_D, "lif.c"), "-lm"])
_lib = ctypes.CDLL(_SO); _P = ctypes.POINTER(ctypes.c_double)
_lib.lif_trial.argtypes = [ctypes.c_int, ctypes.c_int, _P, _P, _P, _P, ctypes.c_uint64, _P]
LIF0 = dict(Tw=100., dt=.5, tau_m=20., tau_s=5., tau_ie=5., G=.3, I0=1.6, sigma=.25, J_EI=8., J_IE=30., ne=20, ni=20, t_count=20.,
            t_ref=2., tau_mi=10., J_EE=0., I0_i=.6, mode=0, ge_bg=.5, gi_bg=.5, sd_ge=.25, tau_bg=3., E_e=5., E_i=-2., theta=1.5, V_reset=1.)
_KEYS = ["Tw", "dt", "tau_m", "tau_s", "tau_ie", "G", "I0", "sigma", "J_EI", "J_IE", "ne", "ni", "t_count", "t_ref", "n_expected", "tau_mi", "J_EE", "I0_i", "mode", "ge_bg", "gi_bg", "sd_ge", "tau_bg", "E_e", "E_i", "theta", "V_reset"]
def _ptr(a): return a.ctypes.data_as(_P)

def lif_counts(cnt_in, lr, bias, lifp, seed):
    """cnt_in: (Ni,) input spike counts; lr: (K1, Ni) log-ratio weights; bias: (K1,), <-1e3 = dead. Returns (K1,) E counts, I count."""
    prm = np.array([lifp[k] for k in _KEYS], float); out = np.zeros(len(bias) + 1)
    cnt_in = np.ascontiguousarray(cnt_in, float); lr = np.ascontiguousarray(lr, float); bias = np.ascontiguousarray(bias, float)
    _lib.lif_trial(len(bias), len(cnt_in), _ptr(cnt_in), _ptr(lr), _ptr(bias), _ptr(prm), ctypes.c_uint64(int(seed)), _ptr(out))
    return out[:-1], out[-1]

def run_bank2(x, K=5, nu0=10., hs=.7, h0=.05, htau=300., eta=.02, s0=R / 20., T=.3, seed=0, lik="bump",
              inp="spikes", post="lif", Ni=100, sig_in=3., in_spikes=200., Ns=300., alpha=.5, corr=True, lif=None, log=None):
    lifp = dict(LIF0, **(lif or {})); lifp["n_expected"] = in_spikes
    n = len(x); P = np.empty(n); rng = np.random.default_rng(seed); srng = np.random.default_rng(seed + 11); lrng = np.random.default_rng(seed + 23)
    cg = np.linspace(0, R, Ni); dc = cg[1] - cg[0]
    prof = lambda mu, sd: (lambda p: p / p.sum() if p.sum() > 1e-300 else np.full(Ni, 1e-300))(np.exp(-.5 * ((cg - mu) / sd) ** 2))
    m = np.full(K, R / 2.); c = np.zeros(K); SS = np.zeros(K); w = np.zeros(K); w[0] = 1.
    A, Bn = s0 * s0, 1.; Hl = h0
    for t in range(n):
        S = A / Bn; H = Hl
        P[t] = float(w @ m) if c.max() > 0 else R / 2.
        live = c > 0
        if inp == "spikes":
            sp = srng.poisson(in_spikes * prof(x[t], sig_in)).astype(float); tot = sp.sum()
            xt = float(sp @ cg / tot) if tot > 0 else x[t]
        else:
            xt = x[t]; sp = in_spikes * prof(xt, sig_in); tot = sp.sum()
        pin = sp / tot if tot > 0 else prof(x[t], sig_in)
        s2 = (nu0 * S + SS) / (nu0 + c); v = s2 * (1 + 1 / np.maximum(c, 1e-9))
        Hu = hs * H
        if post == "lif":
            lr = np.zeros((K + 1, Ni)); bias = np.full(K + 1, -1e9)
            for k in np.flatnonzero(live):
                lr[k] = np.log(np.maximum(prof(m[k], math.sqrt(v[k])) * Ni, 1e-300))
                bias[k] = math.log(max(w[k], 1e-300)) + math.log(1 - Hu) + (sig_in ** 2 / (2 * v[k]) if corr else 0.)
            bias[K] = math.log(Hu)                                   # fresh population: hazard prior, uniform (zero) synapses
            bias = np.maximum(bias, -1e9)
            cnt, nI = lif_counts(sp, lr, bias, lifp, lrng.integers(1 << 62))
            sh = (cnt + alpha * np.append(live, True)) / (cnt.sum() + alpha * (live.sum() + 1))
            wpost, pc = sh[:K], sh[K]
            if log is not None:                                      # exact posterior for comparison
                L = np.zeros(K); spv = sp; tv = spv.sum()
                Wb = np.array([prof(mk, math.sqrt(max(vk - sig_in ** 2, 1.))) for mk, vk in zip(m, v)])
                L[live] = ((Wb @ spv) / tv / dc)[live]
                st = (1 - Hu) * w * L; fr = Hu * U; Z = st.sum() + fr
                log.append(dict(exact=np.append(st / Z, fr / Z), lif=sh, cnt=cnt, nI=nI, bias=bias.copy(), live=live.copy()))
        else:                                                        # agent18 B1.3 path (bump likelihood)
            L = np.zeros(K); spv = sp; tv = spv.sum()
            Wb = np.array([prof(mk, math.sqrt(max(vk - sig_in ** 2, 1.))) for mk, vk in zip(m, v)])
            L[live] = ((Wb @ spv) / tv / dc)[live]
            stay = (1 - Hu) * w * L; fresh = Hu * U * w.sum(); Z = stay.sum() + fresh + 1e-300
            wpost = stay / Z; pc = fresh / Z
            if post == "spikes":
                spk = rng.poisson(Ns * np.append(wpost, pc)); tot_s = spk.sum()
                sh = (spk + alpha * np.append(live, True)) / (tot_s + alpha * (live.sum() + 1))
                wpost, pc = sh[:K], sh[K]
        e2 = float((wpost * (xt - m) ** 2).sum()); ws = float(wpost.sum())
        A = (1 - eta) * A + e2; Bn = (1 - eta) * Bn + ws
        gk = np.where(live, 1., 0.)
        cn = c + gk; k_ = np.where(cn > 0, gk / np.maximum(cn, 1e-9), 0.)
        d = xt - m; SS = SS + gk * d * d * (c / np.maximum(cn, 1e-9)); m = m + k_ * d; c = cn
        w = wpost.copy()
        ex = np.where(live, -np.log(np.maximum(w, 1e-300)), 1e300)
        if T > 0 and live.all():
            z = (ex - ex.max()) / T; p = np.exp(z); p /= p.sum(); j = int(rng.choice(K, p=p))
        else: j = int(np.argmax(ex))
        w[j] = pc; m[j] = xt; c[j] = 1.; SS[j] = 0.
        w /= w.sum(); Hl += (pc - Hl) / htau
    return P
