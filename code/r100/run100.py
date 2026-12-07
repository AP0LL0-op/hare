import sys, os, json, time, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r100"; sys.path.insert(0, "/home/claude/bc/r99"); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap99 as M
P = D.load_all(); SETS = D.SETS; KS = ("a", "th", "floor", "pi0", "c")
R99 = {(r["w"], r["id"]): r["AS2"] for r in json.load(open(os.path.join(HERE, "results99.json")))}
def qmean(p, a):
    sh, qt, r = M.learn(p, a); qt = np.asarray(qt, float); qt = qt[np.isfinite(qt)]; return float(np.mean(qt[len(qt)//4:]))
def simY(p, k, rng):
    a = k["a"]; sh, qt, r = M.learn(p, a); d = p["d"]; n = len(d); w = M.Cm.wr_(p); Dp = qt*r
    dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = a*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((k["c"]*a*dt)**2 + p["z0"]**2)
    ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < Dp, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
    return np.asarray(w(np.where(rng.random(n) < k["pi0"], 0., y)), float)
def shuffled(rep):
    rs = np.random.default_rng(10000 + rep); out = {}
    for w in SETS:
        ids = [p["id"] for p in P[w]]; cols = {k: rs.permutation([R99[(w, i)][k] for i in ids]) for k in KS}
        for j, i in enumerate(ids): out[(w, i)] = {k: float(cols[k][j]) for k in KS}
    return out
SH = {rep: shuffled(rep) for rep in (1, 2)}
def J(x):
    w, i = x; p = P[w][i]; k = (w, p["id"]); o = dict(w=w, id=p["id"], obs=dict(R99[k], q=qmean(p, R99[k]["a"])))
    for rep in (1, 2):
        kn = SH[rep][k]; rng = np.random.default_rng(10000*rep + 1000*SETS.index(w) + i); q = dict(p); q["y"] = simY(p, kn, rng)
        f = M.fit(q); o[f"null{rep}"] = dict(f, q=qmean(q, f["a"]), true=kn)
    return o
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); jobs = [(w, i) for w in SETS for i in range(len(P[w]))]
    if os.environ.get("SMOKE"): jobs = jobs[:2]
    t0 = time.time(); print(f"R100: {len(jobs)} people x 2 null refits on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for k, r in enumerate(pool.imap_unordered(J, jobs, chunksize=4)):
            R.append(r)
            if (k + 1) % 50 == 0: print(f"  {k + 1}/{len(jobs)} done, {time.time() - t0:.0f}s", flush=True)
    json.dump(R, open(os.path.join(HERE, "results100.json"), "w")); print(f"done in {time.time() - t0:.0f}s -> {os.path.join(HERE, 'results100.json')}", flush=True)
