"""R122: GD + engagement state (EN, D121) - frozen form. Hold test |u|/s < theta * g_t, g_t = 1 + K*e_t,
e_t = (.9*e_(t-1) + .1*[previous move was an exact zero]) * (1 - r_(t-1)); adjacent trials only (state carries across blocks; reset of the
contribution only via surprise). K = 1 (chosen on the D121 screen, confirmed held out on 1,116 development people). No new fitted knobs (5, as GD).
Simulation is closed-loop for the state: e_t uses the SIMULATED previous move. Behaviour metrics: hold stickiness and session drift."""
import sys, numpy as np
B = "/home/apollo/biological computing/r110run/bc"
for d in ("r115", "r84"): sys.path.insert(0, f"{B}/{d}")
import harm115 as H
K = 1.0
def _adj(p): return np.r_[False, np.asarray(p["hasnext"][:-1], bool)]
def g_from(z, r, adj, k=K):
    n = len(r); g = np.ones(n); s = 0.
    for t in range(n):
        if adj[t]: s = (.9*s + .1*z[t - 1])*(1 - r[t - 1])
        g[t] = 1 + k*s
    return g
def lik(p, sh, qt, r, at, c, g):
    d, y = p["d"], p["y"]; w = H.Cm.wr_(p); D_ = qt*r; z0 = p["z0"]; T_ = H.TP[:, None, None]; Ph = 0.; Pm = 0.; sg = sh*g
    fu = H.npdf(w(y - d)[None, :], 0., H.F0[:, None]*sh[None, :])
    for x, gw in zip(H.GX, H.GW):
        dk = d[None, :] + x*H.F0[:, None]*sh[None, :]; uk = at[None, :]*dk; hk = (np.abs(uk)[None]/np.maximum(sg, 1e-12) < T_).astype(float)
        Ph = Ph + gw*hk; Pm = Pm + gw*(1 - hk)*H.npdf(w(y[None, :] - uk), 0., np.sqrt((c*uk)**2 + z0**2))[None]
    return H._combine(y, D_, fu, Ph, Pm)
def fit_en(p):
    z = (p["y"] == 0).astype(float); adj = _adj(p)
    def gen():
        for a in H.A:
            sh, qt, r = H.M.learn(p, a); at = H.G.rate(a, qt, r, "GD"); g = g_from(z, r, adj)
            for c in H.CG: yield dict(a=float(a), c=c), lik(p, sh, qt, r, at, c, g)
    return H._best(p, gen(), 5)
def behav(d_, y, adj):
    """Per person: (1) stickiness = P(zero | previous zero) - P(zero | previous move), adjacent trials; (2) drift = zero rate in the last
    third of the session minus the first third; (3) the standard 12-cell profile is computed separately (W.profile4)."""
    z = (y == 0); pz = z[:-1][adj[1:]]; cz = z[1:][adj[1:]]
    st = (cz[pz].mean() - cz[~pz].mean()) if (pz.sum() >= 5 and (~pz).sum() >= 5) else np.nan
    n = len(z); dr = z[2*n//3:].mean() - z[:n//3].mean()
    return st, dr
def sim(p, k, en, rng, reps=20):
    """Own-knob simulation (GD if en is False, GD+EN if True). Returns mean (stickiness, drift) and the mean 12-cell profile over reps."""
    a = k["a"]; sh, qt, r = H.M.learn(p, a); d = p["d"]; n = len(d); w = H.Cm.wr_(p); D_ = qt*r; at = H.G.rate(a, qt, r, "GD"); adj = _adj(p)
    S = []; Pr = []
    for _ in range(reps):
        e1 = rng.normal(0, 1, n); e2 = rng.normal(0, 1, n); u1 = rng.random(n); u2 = rng.random(n); e3 = rng.normal(0, 1, n)
        y = np.zeros(n); s = 0.
        for t in range(n):
            if en and adj[t]: s = (.9*s + .1*float(y[t - 1] == 0))*(1 - r[t - 1])
            g = 1 + K*s if en else 1.
            dt = d[t] + e1[t]*k["floor"]*sh[t]; u = at[t]*dt
            ym = 0. if abs(u)/sh[t] < k["th"]*g else u + e2[t]*np.sqrt((k["c"]*u)**2 + p["z0"]**2)
            yt = d[t] + e3[t]*k["floor"]*sh[t] if u1[t] < D_[t] else ym
            y[t] = 0. if u2[t] < k["pi0"] else float(w(yt))
        S.append(behav(d, y, adj)); Pr.append(H.W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(S, 0), np.nanmean(Pr, 0)
