import sys, os, json, time, itertools, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r101"; sys.path.insert(0, "/home/claude/bc/r99"); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap99 as M
P = D.load_all(); SETS = D.SETS
B0 = (.70, .75, .80, .85); B1 = (-.27, -.36, -.50); COMBOS = list(itertools.product(B0, B1))
amap = lambda b0, b1, c: float(np.clip(b0 + b1*c, .05, .99))
def fitD(p):
    n = len(p["y"]); out = {}
    cache = {}
    for b0, b1 in COMBOS:
        best = (-np.inf,)
        for c in M.CG:
            a = amap(b0, b1, c)
            if a not in cache: cache[a] = M.learn(p, a)
            sh, qt, r = cache[a]
            for lp, L in M.lik(p, a, sh, qt, r, c).items():
                ll = L.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
                if ll[j] > best[0]: best = (float(ll[j]), a, c, lp, j)
        ll, a, c, lp, j = best
        out[f"{b0}_{b1}"] = dict(bic=-2*ll + 4*np.log(n), a=a, c=c, th=float(M.TP[j[0]]), floor=float(M.F0[j[1]]), pi0=float(lp))
    return out
def J1(x): w, i = x; p = P[w][i]; return dict(w=w, id=p["id"], D=fitD(p))
def J2(x):
    w, i, keys, F = x; p = P[w][i]; out = dict(w=w, id=p["id"])
    for k in keys:
        rng = np.random.default_rng(9600 + 1000*SETS.index(w) + i); out["own_" + k] = M.sim(p, F[(w, p["id"])]["D"][k], rng).tolist()
    return out
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); jobs = [(w, i) for w in SETS for i in range(len(P[w]))]
    if os.environ.get("SMOKE"): jobs = jobs[:2]
    t0 = time.time(); print(f"R101: {len(jobs)} people, {len(COMBOS)} rate-from-noise links, {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for k, r in enumerate(pool.imap_unordered(J1, jobs, chunksize=4)):
            R.append(r)
            if (k + 1) % 100 == 0: print(f"  fits {k + 1}/{len(jobs)}, {time.time() - t0:.0f}s", flush=True)
    tot = {f"{b0}_{b1}": sum(r["D"][f"{b0}_{b1}"]["bic"] for r in R) for b0, b1 in COMBOS}
    DL = min(tot, key=tot.get); DO = min([k for k in tot if k.endswith("_-0.27")], key=tot.get); keys = sorted({DL, DO})
    F = {(r["w"], r["id"]): r for r in R}; print("best DL", DL, "best DO", DO, "- simulating ...", flush=True)
    with Pool(n) as pool: S = pool.map(J2, [(w, i, keys, F) for w, i in jobs], chunksize=4)
    json.dump(dict(R=R, S=S, tot=tot, DL=DL, DO=DO), open(os.path.join(HERE, "results101.json"), "w"))
    print(f"done in {time.time() - t0:.0f}s -> {os.path.join(HERE, 'results101.json')}", flush=True)
