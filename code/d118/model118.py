"""D118 (exploratory): two ideas from research-r117-outlier-vs-change, tested together.
Base: GD (graded HARE, R110) with harmonized scoring (R115). Same 5 knobs; no new fitted parameters in any variant.

Idea 1 - slow context belief with a change-biased default (McGuire & Bakst 2022 metalearning; Razmi & Nassar 2022):
  o_t = learned oddball belief = (sum r_s*e_s + 1)/(sum r_s + 1 + B0), e_s = 1 if the outcome after surprise s landed closer to the
  OLD belief than to the surprising outcome (n_old < n_new), weighted by surprise r_s; known only one trial later (causal).
  B0 = prior pseudo-count toward "surprise = change" (start o = 1/(2+B0)... small). Fade: none (session-level) or ETA.
  K*  : gate both the graded boost and the reset probability: q' = q*(1 - o).   K*r : gate the graded boost only.
Idea 2 - snap-back (Razmi & Nassar 2022 return to prior context; Shinohara et al. 2026 deferred decision):
  On trial t, after a surprise on t-1 (r_(t-1)) that the person acted on (y_(t-1) != 0), with probability R_t = r_(t-1)*pi_t the person
  returns to the old belief and makes an ordinary update from there: target u = -y_(t-1) + a*(x_t - B_(t-1)).
  pi_t = N(x_t - B_(t-1); 0, s) / [N(x_t - B_(t-1); 0, s) + N(d_t; 0, s)]  (does the new outcome fit the old belief better?).
  SK*: snap-back with R_t = r_(t-1)*pi_t*o_t (return only as much as the oddball belief allows); S: plain snap-back."""
import sys, numpy as np
B = "/home/apollo/biological computing/r110run/bc"
for d in ("r115", "r84"): sys.path.insert(0, f"{B}/{d}")
import harm115 as H
W, Cm, TP, F0, CG, A, LP, npdf, GX, GW, ETA = H.W, H.Cm, H.TP, H.F0, H.CG, H.A, H.LP, H.npdf, H.GX, H.GW, H.W.ETA
VARIANTS = {  # name: (B0, fade, gate, snap)
    "MISH": None, "GD": None,
    "K4": (4, 0., "both", None), "K9": (9, 0., "both", None), "K4r": (4, 0., "rate", None), "K4f": (4, ETA, "both", None),
    "S": (None, None, None, "plain"), "SK4": (4, 0., "both", "o"),
}
def oddball_belief(p, r, B0, fade):
    n = len(r); o = np.empty(n); c = [0., 0.]; prev = None
    for t in range(n):
        if prev is not None: c[0] = c[0]*(1 - fade) + prev[0]*prev[1]; c[1] = c[1]*(1 - fade) + prev[0]
        o[t] = (c[0] + 1)/(c[1] + 2 + B0)
        prev = (r[t], float(p["n_old"][t] < p["n_new"][t])) if (p["hasnext"][t] and np.isfinite(p["n_old"][t])) else None
    return o
def snap_terms(p, sh, r):
    """Per trial t: previous surprise r_(t-1), previous move y_(t-1), x_t - B_(t-1); valid only if t-1 and t are adjacent trials."""
    d, y, n = p["d"], p["y"], len(p["d"]); w = Cm.wr_(p)
    rp = np.zeros(n); yp = np.zeros(n); xo = np.zeros(n); ok = np.zeros(n, bool)
    rel = np.asarray(p["rel"], float)
    for t in range(1, n):
        if p["hasnext"][t - 1] and np.isfinite(rel[t - 1]) and abs(float(w(rel[t - 1] - y[t - 1] - d[t]))) < 1e-6:
            ok[t] = True; rp[t] = r[t - 1]; yp[t] = y[t - 1]; xo[t] = float(w(rel[t - 1]))
    po = npdf(xo, 0., sh); pn = npdf(d, 0., sh); pi = po/(po + pn + 1e-300)
    return ok & (yp != 0), rp, yp, xo, pi
def lik(p, a, sh, qt, r, at, c, R=None, ur=None):
    d, y = p["d"], p["y"]; w = Cm.wr_(p); D = qt*r; z0 = p["z0"]; T_ = TP[:, None, None]; Ph = 0.; Pm = 0.
    fu = npdf(w(y - d)[None, :], 0., F0[:, None]*sh[None, :])
    for x, g in zip(GX, GW):
        dk = d[None, :] + x*F0[:, None]*sh[None, :]; uk = at[None, :]*dk; hk = (np.abs(uk)[None]/sh < T_).astype(float)
        Ph = Ph + g*hk; Pm = Pm + g*(1 - hk)*npdf(w(y[None, :] - uk), 0., np.sqrt((c*uk)**2 + z0**2))[None]
    if R is None: R = np.zeros(len(d)); fr = np.zeros(len(d))
    else: fr = npdf(w(y - ur), 0., np.sqrt((c*ur)**2 + z0**2))
    z = (y == 0); out = {}
    for lp in LP:
        nz = (1 - lp)*(R*fr + (1 - R)*(D*fu[None] + (1 - D)*Pm))
        zz = lp + (1 - lp)*(1 - R)*(1 - D)*Ph
        out[lp] = np.log(np.where(z[None, None, :], zz, nz) + 1e-300)
    return out
def parts(p, a, v):
    sh, qt, r = H.M.learn(p, a)
    if v == "MISH": return sh, qt, r, np.full(len(r), a), None, None
    if v == "GD": return sh, qt, r, np.minimum(a + (1 - a)*qt*r, .999), None, None
    B0, fade, gate, snap = VARIANTS[v]; q2 = qt; o = None
    if B0 is not None:
        o = oddball_belief(p, r, B0, fade)
        at = np.minimum(a + (1 - a)*qt*r*(1 - o), .999)
        if gate == "both": q2 = qt*(1 - o)
    else: at = np.minimum(a + (1 - a)*qt*r, .999)
    R = ur = None
    if snap:
        ok, rp, yp, xo, pi = snap_terms(p, sh, r)
        R = np.where(ok, rp*pi*(o if snap == "o" else 1.), 0.); ur = -yp + a*xo
    return sh, q2, r, at, R, ur
def fit(p, v):
    def gen():
        for a in A:
            sh, q2, r, at, R, ur = parts(p, a, v)
            for c in CG: yield dict(a=float(a), c=c), lik(p, a, sh, q2, r, at, c, R, ur)
    return H._best(p, gen(), 5)
