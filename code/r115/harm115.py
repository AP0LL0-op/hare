"""R115: harmonized scoring. Every model scores an exact-zero move (y == 0, a hold / non-update / lapse) as a discrete outcome: its probability P(y = 0).
Every non-zero move is scored with the model's density for that move. All models then use the same reference measure (point mass at 0 + Lebesgue
elsewhere), so their likelihoods and BICs are directly comparable. Nothing else in any model changes: same equations, same knobs, same grids
or optimizer as in R99 (Mish), R80 (M1S-h), R104a/b (RBO, RBO-S), R110 (GD), R113 (T1), R112 (N21), plus the plain delta rule.
Change from before: the zero component N(y; 0, z0) (HARE family, RBO family, delta) and N(y; 0, 1) (N21) are replaced by a point mass.
z0 keeps its other role (floor of the update-noise spread) unchanged."""
import sys, math, numpy as np
B = "/home/apollo/biological computing/r110run/bc"
for d in ("r112", "r113", "r110", "r104", "r99", "r84", "d93", "r62"): sys.path.insert(0, f"{B}/{d}")
import graded110 as G, swap99 as MS, swap93 as M93, rbo104 as RB, rbos104 as RS, told113 as T, n21 as N
M = G.M; Cm, W, TP, F0, CG, A, LP, npdf, GX, GW = M.Cm, M.W, M.TP, M.F0, M.CG, M.A, M.LP, M.npdf, M.GX, M.GW
def _combine(y, D, fu, Ph, Pm):
    """HARE family: y==0 -> lapse + (1-lapse)(1-D)*P(hold);  y!=0 -> (1-lapse)[D*f_reset + (1-D)*f_move]."""
    z = (y == 0)
    out = {}
    for lp in LP:
        nz = (1 - lp)*(D*fu[None] + (1 - D)*Pm)
        zz = lp + (1 - lp)*(1 - D)*Ph
        out[lp] = np.log(np.where(z[None, None, :], zz, nz) + 1e-300)
    return out
def lik_hare(p, sh, qt, r, at, c):
    d, y = p["d"], p["y"]; w = Cm.wr_(p); D = qt*r; z0 = p["z0"]; T_ = TP[:, None, None]; Ph = 0.; Pm = 0.
    fu = npdf(w(y - d)[None, :], 0., F0[:, None]*sh[None, :])
    for x, g in zip(GX, GW):
        dk = d[None, :] + x*F0[:, None]*sh[None, :]; uk = at[None, :]*dk; hk = (np.abs(uk)[None]/sh < T_).astype(float)
        Ph = Ph + g*hk; Pm = Pm + g*(1 - hk)*npdf(w(y[None, :] - uk), 0., np.sqrt((c*uk)**2 + z0**2))[None]
    return _combine(y, D, fu, Ph, Pm)
def _best(p, gen, k):
    best = (-np.inf,); n = len(p["y"])
    for meta, L in gen:
        for lp, LL in L.items():
            ll = LL.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), meta, lp, j)
    ll, meta, lp, j = best
    return dict(bic=-2*ll + k*np.log(n), ll=ll, pi0=float(lp), th=float(TP[j[0]]), floor=float(F0[j[1]]), **meta)
def fit_gd(p, told=None):
    def gen():
        for a in A:
            sh, qt, r = (T.learn_told(p, a, told == "T2") if told else M.learn(p, a)); at = G.rate(a, qt, r, "GD")
            for c in CG: yield dict(a=float(a), c=c), lik_hare(p, sh, qt, r, at, c)
    return _best(p, gen(), 5)
def fit_mish(p):
    def gen():
        for a in A:
            sh, qt, r = M.learn(p, a); at = np.full(len(p["d"]), a)
            for c in CG: yield dict(a=float(a), c=c), lik_hare(p, sh, qt, r, at, c)
    return _best(p, gen(), 5)
def fit_m1sh(p):
    def gen():
        for a in A:
            sh, hh, qt, r = M93.N.learn(p, a); at = np.full(len(p["d"]), a)
            yield dict(a=float(a)), lik_hare(p, sh, qt, r, at, .45)
    return _best(p, gen(), 4)
def fit_rbos(p):
    sig = np.asarray(p["sig"], float); d, y = p["d"], p["y"]; w = Cm.wr_(p); z0 = p["z0"]; T_ = TP[:, None, None]; zmask = (y == 0)
    def gen():
        for H in RS.HG:
            for k in RS.KG:
                at = RB.alpha(p, H, k); sh = k*sig
                for c in CG:
                    Ph = 0.; Pm = 0.
                    for x, g in zip(GX, GW):
                        dk = d[None, :] + x*F0[:, None]*sh[None, :]; uk = at[None, :]*dk; hk = (np.abs(uk)[None]/sh < T_).astype(float)
                        Ph = Ph + g*hk; Pm = Pm + g*(1 - hk)*npdf(w(y[None, :] - uk), 0., np.sqrt((c*uk)**2 + z0**2))[None]
                    yield dict(H=H, k=k, c=c), {lp: np.log(np.where(zmask[None, None, :], lp + (1 - lp)*Ph, (1 - lp)*Pm) + 1e-300) for lp in LP}
    return _best(p, gen(), 6)
def _fit_simple(p, rates, k):
    d, y, z0 = p["d"], p["y"], p["z0"]; w = Cm.wr_(p); zmask = (y == 0); n = len(y); best = (-np.inf,)
    for meta, u in rates:
        for c in (RB.CR if "H" in meta else CG):
            body = npdf(w(y - u), 0., np.sqrt((c*u)**2 + z0**2))
            for lp in LP:
                ll = float(np.log(np.where(zmask, lp, (1 - lp)*body) + 1e-300).sum())
                if ll > best[0]: best = (ll, dict(meta, c=c), lp)
    ll, meta, lp = best; return dict(bic=-2*ll + k*np.log(n), ll=ll, pi0=float(lp), **meta)
def fit_rbo(p): return _fit_simple(p, ((dict(H=H, k=k), RB.alpha(p, H, k)*p["d"]) for H in RB.HG for k in RB.KG), 4)
def fit_delta(p): return _fit_simple(p, ((dict(a=float(a)), a*p["d"]) for a in A), 3)
# ---- N21 with discrete zeros (identical model otherwise; n21.py's loglik is the verified port)
def n21_loglik_discrete(x, fit, Dd, space, unif=.05):
    ll_soft, P = N.loglik(x, fit, Dd, space, unif=unif, ret_parts=True)
    t = N.full_params(x, fit); UP, PE = Dd["UP"], Dd["PE"]
    wt = P["wt"]; like = N.npdf(UP - P["UPm"], 0, wt); alt = N.npdf(UP - P["UPa"], 0, wt)
    ce = P["ce"]; noP, totP = P["noP"], P["totP"]
    # recover the normalized non-binarized weights a, b exactly as in loglik
    pScale = t[8]/N.npdf(0, 0, t[12]); noU = N.npdf(P["UPm"], 0, t[12])*pScale; sf = np.where(noU > 1, 1/np.maximum(noU, 1e-300), 1.); noU = noU*sf
    noUc = N.npdf(P["UPa"], 0, t[12])*pScale; totUc = N.npdf(P["UPa"], PE, t[12])*pScale
    sfc = np.where(noUc + totUc > 1, 1/np.maximum(noUc + totUc, 1e-300), 1.); noUc, totUc = noUc*sfc, totUc*sfc
    tb = np.clip(noU, 0, 1); tbc = np.clip(noUc + totUc, 0, 1); a = (1 - ce)*(1 - tb); b = ce*(1 - tbc)
    s = a + (noU*(1 - ce) + noUc*ce) + (totUc*ce) + b; a, b = a/s, b/s
    zero = (UP == 0)
    p_zero = (1 - unif)*noP
    d_nz = (1 - unif)*(a*like + N.npdf(UP, PE, 1)*totP + alt*b) + unif/space
    ll = np.log(np.where(zero, p_zero, d_nz) + 1e-300)
    return ll
def fit_n21(p, starts=4, seed=0):
    from scipy.optimize import minimize
    Dd = N.prep(p); space = float(p["rng"]); fitset = N.FIT_ALL if Dd["isOdd"].any() else N.FIT_CP
    lb, ub = N.LB[fitset], np.minimum(N.UB[fitset], 1e3); rng = np.random.default_rng(seed); best = None
    x0s = [np.array([N.PRIOR_MEAN[i] for i in fitset])] + [lb + rng.random(len(fitset))*(ub - lb) for _ in range(starts)]
    for x0 in x0s:
        x0 = np.clip(x0, lb + 1e-6, ub - 1e-6)
        r = minimize(lambda x: -n21_loglik_discrete(x, fitset, Dd, space).sum(), x0, method="L-BFGS-B", bounds=list(zip(lb, ub)), options=dict(maxiter=2000))
        if best is None or r.fun < best.fun: best = r
    n = len(Dd["UP"]); k = len(fitset)
    return dict(bic=float(2*best.fun + k*math.log(n)), ll=float(-best.fun), k=k, x=best.x.tolist(), fit=fitset, n=n)
MODELS = dict(GD=fit_gd, T1=lambda p: fit_gd(p, "T1"), MISH=fit_mish, M1SH=fit_m1sh, RBOS=fit_rbos, RBO=fit_rbo, DELTA=fit_delta, N21=fit_n21)
