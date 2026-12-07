import sys, os, json, time, itertools, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r103"; sys.path.insert(0, "/home/claude/bc/r99"); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap99 as M
P = D.load_all(); SETS = D.SETS
QG = (.2, .35, .5, .65, .8, .95); DG = list(itertools.product((.35, .5, .65), (.2, .4)))
def best_of(p, a, sh, qarr, r, c):
    b = (-np.inf,)
    for lp, L in M.lik(p, a, sh, qarr, r, c).items():
        ll = L.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
        if ll[j] > b[0]: b = (float(ll[j]), lp, j)
    return b
def J1(x):
    w, i = x; p = P[w][i]; n = len(p["y"]); ones = np.ones(n)
    QF = {q: (-np.inf,) for q in QG}; QD = {k: (-np.inf,) for k in DG}
    for a in M.A:
        sh, qt, r = M.learn(p, a)
        for c in M.CG:
            for q in QG:
                ll, lp, j = best_of(p, a, sh, q*ones, r, c)
                if ll > QF[q][0]: QF[q] = (ll, a, c, lp, j, q)
            for g0, g1 in DG:
                q = float(np.clip(g0 + g1*c, .05, .99)); ll, lp, j = best_of(p, a, sh, q*ones, r, c)
                if ll > QD[(g0, g1)][0]: QD[(g0, g1)] = (ll, a, c, lp, j, q)
    pk = lambda b, k: dict(ll=b[0], bic=-2*b[0] + k*np.log(n), a=b[1], c=b[2], pi0=float(b[3]), th=float(M.TP[b[4][0]]), floor=float(M.F0[b[4][1]]), q=b[5])
    QFo = {str(q): pk(QF[q], 5) for q in QG}; qb = max(QF, key=lambda q: QF[q][0])
    return dict(w=w, id=p["id"], QF=QFo, QT=pk(QF[qb], 6), QD={f"{g0}_{g1}": pk(QD[(g0, g1)], 5) for g0, g1 in DG})
def simq(p, k, rng, reps=20):
    a = k["a"]; sh, qt, r = M.learn(p, a); d = p["d"]; n = len(d); w = M.Cm.wr_(p); Dp = k["q"]*r; out = []; s_ = k["c"]*a
    for _ in range(reps):
        dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = a*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((s_*dt)**2 + p["z0"]**2)
        ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < Dp, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
        y = np.where(rng.random(n) < k["pi0"], 0., y); y = w(y); out.append(M.W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
def J2(x):
    w, i, qf, qd, F = x; p = P[w][i]; r = F[(w, p["id"])]; out = dict(w=w, id=p["id"])
    for name, k in (("QF", r["QF"][qf]), ("QT", r["QT"]), ("QD", r["QD"][qd])):
        rng = np.random.default_rng(9600 + 1000*SETS.index(w) + i); out["own_" + name] = simq(p, k, rng).tolist()
    return out
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); jobs = [(w, i) for w in SETS for i in range(len(P[w]))]
    if os.environ.get("SMOKE"): jobs = jobs[:2]
    t0 = time.time(); print(f"R103: {len(jobs)} people, q forms, {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for k, r in enumerate(pool.imap_unordered(J1, jobs, chunksize=4)):
            R.append(r)
            if (k + 1) % 100 == 0: print(f"  fits {k + 1}/{len(jobs)}, {time.time() - t0:.0f}s", flush=True)
    tf = {q: sum(r["QF"][q]["bic"] for r in R) for q in R[0]["QF"]}; td = {k: sum(r["QD"][k]["bic"] for r in R) for k in R[0]["QD"]}
    qf = min(tf, key=tf.get); qd = min(td, key=td.get); F = {(r["w"], r["id"]): r for r in R}; print("best shared q", qf, "best derived", qd, "- simulating ...", flush=True)
    with Pool(n) as pool: S = pool.map(J2, [(w, i, qf, qd, F) for w, i in jobs], chunksize=4)
    json.dump(dict(R=R, S=S, qf=qf, qd=qd), open(os.path.join(HERE, "results103.json"), "w"))
    print(f"done in {time.time() - t0:.0f}s -> {os.path.join(HERE, 'results103.json')}", flush=True)
