"""D90 T1: free c per person; recovery null with c = .45."""
import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D, swap84 as M
PS, N, W = M.PS, M.N, M.W
CG = [.15, .25, .35, .45, .6, .8, 1.0]
P = D.load_all(); SETS = D.SETS
F = {(r["w"], r["id"]): r["N"] for r in json.load(open("/home/claude/bc/r84/fits84b.json"))}
def fitc(p):
    best = (-np.inf,)
    for a in M.A:
        sh, hh, qt, r = N.learn(p, a)
        for c in CG:
            for lp, Mm in PS.lik(p, a, sh, qt, r, c=c, hard=True).items():
                ll = Mm.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
                if ll[j] > best[0]: best = (float(ll[j]), float(a), c, lp, j)
    ll, a, c, lp, j = best; n = len(p["y"])
    return dict(bic=-2*ll + 5*np.log(n), a=a, c=c, th=float(M.TP[j[0]]), floor=float(M.F0[j[1]]), pi0=float(lp))
def simY(p, k, c, rng):
    a = k["a"]; sh, hh, qt, r = N.learn(p, a); d = p["d"]; n = len(d); w = PS.Cm.wr_(p); D_ = qt*r
    u = a*(d + rng.normal(0, 1, n)*k["floor"]*sh); ut = u + rng.normal(0, 1, n)*np.sqrt((c*u)**2 + p["z0"]**2)
    ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < D_, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
    return np.asarray(w(np.where(rng.random(n) < k["pi0"], 0., y)), float)
def J(x):
    w, i, rec = x; p = P[w][i]
    if not rec: return dict(w=w, id=p["id"], fit=fitc(p))
    rng = np.random.default_rng(9000 + 1000*SETS.index(w) + i); q = dict(p); q["y"] = simY(p, F[(w, p["id"])], .45, rng)
    return dict(w=w, id=p["id"], rec=fitc(q), true=F[(w, p["id"])])
if __name__ == "__main__":
    rs = np.random.default_rng(90); REC = [(w, int(i), True) for w in SETS for i in rs.choice(len(P[w]), min(20, len(P[w])), replace=False)]
    jobs = [(w, i, False) for w in SETS for i in range(len(P[w]))] + REC
    with Pool(2) as pool: R = pool.map(J, jobs, chunksize=6)
    json.dump(R, open("t1.json", "w")); print("done", flush=True)
