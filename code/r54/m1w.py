"""R54: M1 self-taught learner vs W (same learner, world noise estimated from consecutive outcomes only). See PREREG.md.
M1 code follows fit41.py (mode "M1") verbatim in logic; W changes only where the noise estimate comes from."""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(HERE)
for d in ("r41", "r36", "r35", "r28", "r26d", "r25", "r24"): sys.path.insert(0, os.path.join(BASE, d))
import fit35 as F5, fit36 as F6
from fit28 import npdf, A, F0
from fit26d import profile4
BE, C, TP, LP, ETA = F5.BE, F5.C, F5.TP, F5.LP, F6.ETA
SETS = ("controls", "2019", "pt1", "t2", "b1", "b2", "b3")
GENERIC_R41 = dict(a=.6, th=.175, floor=.3, pi0=.075)        # R41 generic M1 knobs (2021 medians), for the baseline check

def frac(c): return (c[0] + 1)/(c[1] + 2)
def fade_add(c, rr, g): c[0] *= (1 - ETA); c[1] *= (1 - ETA); c[0] += rr*max(g, 0.); c[1] += rr*abs(g)
def detect_s(d, a, sh, H, U): S = sh**2*2/(2 - a); g = np.exp(-0.5*d*d/S)/np.sqrt(2*np.pi*S); return H*U/(H*U + (1 - H)*g)

def add_dists(P, p, circ):                                   # fit41.add_dists verbatim
    wr = F5.wrap if circ else (lambda z: np.asarray(z, float)); no, nn, xd = [], [], []
    for r in P["seq"]:
        d, y = np.asarray(r["d"], float), np.asarray(r["y"], float); n = len(d); m = np.ones(n, bool); m[0] = False
        if "vis" in r: m &= ~r["vis"]
        o = np.full(n, np.nan); w_ = np.full(n, np.nan); rel = np.full(n, np.nan)
        rel[:-1] = d[1:] + y[:-1]; o[:-1] = np.abs(wr(rel[:-1])); w_[:-1] = np.abs(wr(rel[:-1] - d[:-1]))
        no.append(o[m]); nn.append(w_[m]); xd.append(rel[m])
    p["n_old"], p["n_new"], p["rel"] = np.concatenate(no), np.concatenate(nn), np.concatenate(xd); p["circ"] = circ; return p

def learn(p, a, model):
    """Per-trial noise estimate sh (world SD), hazard hh, jump gain qt. model 'M1' (fit41) or 'W' (world-only noise)."""
    d, U, n = p["d"], p["U"], len(p["d"]); sh = np.empty(n); hh = np.empty(n); qt = np.empty(n)
    wr = F5.wrap if p["circ"] else (lambda z: z)
    S = (p["rng"]/6.)**2*2/(2 - a); neff = 0.; rs = 0.; prev = None; cq = [0., 0.]
    V = (p["rng"]/6.)**2; nw = 0.
    for t in range(n):
        if model == "W": sh[t] = np.sqrt(V); Sd = V*2/(2 - a)
        else: sh[t] = np.sqrt(S*(2 - a)/2); Sd = S
        H = (rs + 1)/(t + 2); hh[t] = H
        if prev is not None: fade_add(cq, prev[0], prev[1])
        qt[t] = frac(cq)
        g = np.exp(-0.5*d[t]**2/Sd)/np.sqrt(2*np.pi*Sd); r = H*U/(H*U + (1 - H)*g)
        if p["hasnext"][t]:
            n_new = p["n_new"][t]; n_ord = float(abs(wr(p["rel"][t] - a*d[t]))); prev = (r, (n_ord - n_new)/sh[t])
        else: prev = None
        w = 1 - r; eta = max(1/(neff + 2), ETA); S += eta*w*(d[t]**2 - S); neff += w; rs += r
        if model == "W" and t > 0 and p["blk"][t] == p["blk"][t - 1] and p["hasnext"][t - 1]:
            dx = p["n_new"][t - 1]                            # |x_t - x_(t-1)|: two world outcomes, no prediction involved
            gx = np.exp(-0.25*dx*dx/V)/np.sqrt(4*np.pi*V); rx = H*U/(H*U + (1 - H)*gx)
            ew = max(1/(nw + 2), ETA); V += ew*(1 - rx)*(dx*dx/2 - V); nw += 1 - rx
    return sh, hh, qt

def lik(p, a, sh, hh, qt):                                    # fit41.lik with pc = 1 (M1)
    d, y = p["d"], p["y"]; zero = npdf(y, 0, p["z0"]); r = detect_s(d, a, sh, hh, p["U"]); u = a*d; D = qt*r
    hold = 1/(1 + np.exp(-(TP[:, None] - np.abs(u)[None, :]/sh[None, :])/BE))
    P = npdf(y[None, :], u[None, :], np.sqrt((F0[:, None]*sh[None, :])**2 + (C*u)[None, :]**2)); fu = npdf(y[None, :], d[None, :], F0[:, None]*sh[None, :])
    body = D*fu[None] + (1 - D)*(hold[:, None, :]*zero + (1 - hold)[:, None, :]*P[None])
    return {lp: np.log(lp*zero + (1 - lp)*body + 1e-300) for lp in LP}

def fit(p, model):
    best = (-np.inf,)
    for a in A:
        sh, hh, qt = learn(p, a, model)
        for lp, M in lik(p, a, sh, hh, qt).items():
            ll = M.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), a, lp, j)
    ll, a, lp, j = best; n = len(p["y"])
    return dict(bic=-2*ll + 4*np.log(n), a=float(a), th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n)

def sim(p, kn, model, rng, reps=20):                          # one-step simulation (fit47.sim logic, q = 1)
    a = kn["a"]; sh, hh, qt = learn(p, a, model); d = p["d"]; N = len(d)
    D = qt*detect_s(d, a, sh, hh, p["U"]); u = a*d; hold = 1/(1 + np.exp(-(kn["th"] - np.abs(u)/sh)/BE)); sd = np.sqrt((kn["floor"]*sh)**2 + (C*u)**2); out = []
    for _ in range(reps):
        a1, a2, a3 = rng.random(N), rng.random(N), rng.random(N)
        y = np.where(a2 < D, d + rng.normal(0, 1, N)*kn["floor"]*sh, np.where(a3 < hold, 0., rng.normal(u, sd))); y = np.where(a1 < kn["pi0"], 0., y)
        out.append(profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0), sh

def runs_abs(P, circ):                                        # sim40.runs_abs verbatim
    wr = F5.wrap if circ else (lambda z: np.asarray(z, float)); out = []
    for r in P["seq"]:
        d, y = np.asarray(r["d"], float), np.asarray(r["y"], float); b = np.r_[0., np.cumsum(y)[:-1]]
        x = wr(b + d) if circ else b + d; n = len(d); m = np.ones(n, bool); m[0] = False
        if "vis" in r: m &= ~r["vis"]
        out.append(dict(x=x, d=d, y=y, m=m, ctx=r["ctx"], sig=np.broadcast_to(np.asarray(r["sig"], float), (n,)).astype(float), H=r["H"]))
    return out

def play(runs, k, model, U, rng_scale, circ, rng):            # fit41.play mode M1; W: noise from consecutive outcomes
    wr = F5.wrap if circ else (lambda z: z)
    a = k["a"]; S = (rng_scale/6.)**2*2/(2 - a); V = (rng_scale/6.)**2; nw = 0.; neff = 0.; rs = 0.; t_all = 0; cq = [0., 0.]; D_out, Y_out = [], []
    for r in runs:
        b = 0.; prev = None; xp_ = None; dd, yy = [], []
        for t in range(len(r["x"])):
            x = r["x"][t]; d = float(wr(x - b)); H = (rs + 1)/(t_all + 2)
            if model == "W": sh = np.sqrt(V); Sd = V*2/(2 - a)
            else: sh = np.sqrt(S*(2 - a)/2); Sd = S
            if prev is not None:
                rp, xp, bp, dp = prev; fade_add(cq, rp, (abs(wr(x - (bp + a*dp))) - abs(wr(x - xp)))/sh)
            q = frac(cq); gpdf = np.exp(-0.5*d*d/Sd)/np.sqrt(2*np.pi*Sd); rr = H*U/(H*U + (1 - H)*gpdf)
            if rng.random() < k["pi0"]: y = 0.
            elif rng.random() < q*rr: y = rng.normal(d, k["floor"]*sh)
            else:
                u = a*d; hold = 1/(1 + np.exp(-(k["th"] - abs(u)/sh)/BE))
                y = 0. if rng.random() < hold else rng.normal(u, np.sqrt((k["floor"]*sh)**2 + (C*u)**2))
            dd.append(d); yy.append(y); prev = (rr, x, b, d)
            w = 1 - rr; eta = max(1/(neff + 2), ETA); S += eta*w*(d*d - S); neff += w; rs += rr; t_all += 1
            if model == "W" and xp_ is not None:
                dx = abs(float(wr(x - xp_))); gx = np.exp(-0.25*dx*dx/V)/np.sqrt(4*np.pi*V); rx = H*U/(H*U + (1 - H)*gx)
                ew = max(1/(nw + 2), ETA); V += ew*(1 - rx)*(dx*dx/2 - V); nw += 1 - rx
            xp_ = x; b = float(wr(b + y))
        D_out.append(np.array(dd)); Y_out.append(np.array(yy))
    return D_out, Y_out

def load(w):
    circ = F6.CIRC[w]; out = []
    for x in F5.DATA[w]():
        p = add_dists(x, F6.flatten_b(x, circ), circ); p["w"] = w; p["runs"] = runs_abs(x, circ); out.append(p)
    return out
