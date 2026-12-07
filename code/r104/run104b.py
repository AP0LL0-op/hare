import sys, os, json, time, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r104"; sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/bc/r99"); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap99 as M, rbos104 as RB
P = D.load_all(); SETS = D.SETS
A2 = {(r["w"], r["id"]): r["AS2"] for r in json.load(open(os.path.join(HERE, "results99.json")))}
def simA(p, k, rng):
    a = k["a"]; sh, qt, r = M.learn(p, a); d = p["d"]; n = len(d); w = M.Cm.wr_(p); Dp = qt*r
    dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = a*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((k["c"]*a*dt)**2 + p["z0"]**2)
    ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < Dp, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
    return np.asarray(w(np.where(rng.random(n) < k["pi0"], 0., y)), float)
SUB = set(map(tuple, np.array([(w, i) for w in SETS for i in range(len(P[w]))], dtype=object)[np.random.default_rng(104).choice(963, 200, replace=False)].tolist()))
def J(x):
    w, i = x; p = P[w][i]; f = RB.fit(p); o = dict(w=w, id=p["id"], rbo=f)
    rng = np.random.default_rng(10500 + 1000*D.SETS.index(w) + i); q = dict(p); q["y"] = RB.simY(p, f, rng); o["rec"] = RB.fit(q)
    if (w, i) in SUB:
        o["mr_rbo_data"] = dict(rbo=o["rec"]["bic"], mish=M.fit(q)["bic"])
        q2 = dict(p); q2["y"] = simA(p, A2[(w, p["id"])], rng); o["mr_mish_data"] = dict(rbo=RB.fit(q2)["bic"], mish=M.fit(q2)["bic"])
    return o
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); jobs = [(w, i) for w in SETS for i in range(len(P[w]))]
    if os.environ.get("SMOKE"): jobs = jobs[:2]
    t0 = time.time(); print(f"R104b: RBO-S fits + recovery, {len(jobs)} people, {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for k, r in enumerate(pool.imap_unordered(J, jobs, chunksize=4)):
            R.append(r)
            if (k + 1) % 100 == 0: print(f"  {k + 1}/{len(jobs)}, {time.time() - t0:.0f}s", flush=True)
    json.dump(R, open(os.path.join(HERE, "results104b.json"), "w")); print(f"done in {time.time() - t0:.0f}s -> {os.path.join(HERE, 'results104b.json')}", flush=True)
