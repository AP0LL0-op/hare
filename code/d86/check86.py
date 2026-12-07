import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D, swap84 as M, expl84 as X
PS, W = M.PS, M.W
P = D.load_all(); SETS = D.SETS; F = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/r84/fits84b.json"))}
BINS = [(2, 4), (4, np.inf)]
def fitNT(p):
    best = (-np.inf,)
    for a in M.A:
        sh, hh, qt, r = X.learn_X(p, a, "NT")
        for lp, Mm in PS.lik(p, a, sh, qt, r, hard=True).items():
            ll = Mm.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), float(a), lp, j)
    ll, a, lp, j = best
    return dict(a=a, th=float(M.TP[j[0]]), floor=float(M.F0[j[1]]), pi0=float(lp))
def masks(p):
    n = len(p["d"]); early = np.zeros(n, bool); early[:30] = True
    sw = np.zeros(n, bool); s = np.broadcast_to(p["sig"], (n,))
    for t in np.where((s[1:] != s[:-1]) & (p["blk"][1:] == p["blk"][:-1]))[0] + 1: sw[t:t + 10] = True
    return early, sw
def counts(d, y, sig, ctx, m):
    z = np.abs(d)/sig; full = (np.abs(y) >= .5) & (y/np.where(d == 0, 1, d) > .8); out = []
    for lo, hi in BINS:
        for mm in (m, ~m):
            k = (ctx == "CP") & (z >= lo) & (z < hi) & mm; out += [int(k.sum()), float(full[k].sum())]
    return out          # per bin: [n_in, full_in, n_out, full_out]
def simY(p, kn, learned, rng):
    a = kn["a"]; sh, hh, qt, r = learned; d = p["d"]; n = len(d); w = M.PS.Cm.wr_(p); D_ = qt*r
    u = a*(d + rng.normal(0, 1, n)*kn["floor"]*sh); ut = u + rng.normal(0, 1, n)*np.sqrt((M.PS.C*u)**2 + p["z0"]**2)
    ym = np.where(np.abs(u)/sh < kn["th"], 0., ut); y = np.where(rng.random(n) < D_, d + rng.normal(0, 1, n)*kn["floor"]*sh, ym)
    return w(np.where(rng.random(n) < kn["pi0"], 0., y))
def J(x):
    w, i = x; p = P[w][i]; kN = F[(w, p["id"])]["N"]; kT = fitNT(p); e, sw = masks(p)
    o = dict(w=w, id=p["id"], kNT=kT, h_e=counts(p["d"], p["y"], p["sig"], p["ctx"], e), h_s=counts(p["d"], p["y"], p["sig"], p["ctx"], sw))
    for tag, kn, lr in (("N", kN, M.N.learn(p, kN["a"])), ("NT", kT, X.learn_X(p, kT["a"], "NT"))):
        rng = np.random.default_rng(8600 + 1000*SETS.index(w) + i); ce = np.zeros(8); cs = np.zeros(8)
        for _ in range(20):
            y = simY(p, kn, lr, rng); ce += counts(p["d"], y, p["sig"], p["ctx"], e); cs += counts(p["d"], y, p["sig"], p["ctx"], sw)
        o[tag + "_e"] = (ce/20).tolist(); o[tag + "_s"] = (cs/20).tolist()
    return o
if __name__ == "__main__":
    with Pool(2) as pool: R = pool.map(J, [(w, i) for w in SETS for i in range(len(P[w]))], chunksize=8)
    json.dump(R, open("/home/claude/bc/d86/raw86.json", "w")); print("done")
