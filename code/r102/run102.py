import sys, os, json, time, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r102"; sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap102 as M
P = D.load_all(); SETS = D.SETS
def J1(x):
    w, i = x; p = P[w][i]; n = len(p["y"]); G = {str(e): M.fit_eta(p, e) for e in M.EG}
    et = M.eta_task(p); ET = M.fit_eta(p, et)
    eb = max(G, key=lambda e: G[e]["ll"]); EP = dict(G[eb], bic=-2*G[eb]["ll"] + 6*np.log(n))
    return dict(w=w, id=p["id"], G=G, ET=ET, EP=EP)
def J2(x):
    w, i, gbest, F = x; p = P[w][i]; r = F[(w, p["id"])]; out = dict(w=w, id=p["id"])
    for name, k in (("ET", r["ET"]), ("EP", r["EP"]), ("G", r["G"][gbest])):
        rng = np.random.default_rng(9600 + 1000*SETS.index(w) + i); out["own_" + name] = M.sim(p, k, rng).tolist()
    return out
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); jobs = [(w, i) for w in SETS for i in range(len(P[w]))]
    if os.environ.get("SMOKE"): jobs = jobs[:2]
    t0 = time.time(); print(f"R102: {len(jobs)} people, eta grid {M.EG} + task eta, {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for k, r in enumerate(pool.imap_unordered(J1, jobs, chunksize=4)):
            R.append(r)
            if (k + 1) % 100 == 0: print(f"  fits {k + 1}/{len(jobs)}, {time.time() - t0:.0f}s", flush=True)
    tot = {e: sum(r["G"][e]["bic"] for r in R) for e in R[0]["G"]}; gbest = min(tot, key=tot.get); F = {(r["w"], r["id"]): r for r in R}
    print("shared-eta totals:", {e: round(v) for e, v in tot.items()}, "- simulating ...", flush=True)
    with Pool(n) as pool: S = pool.map(J2, [(w, i, gbest, F) for w, i in jobs], chunksize=4)
    json.dump(dict(R=R, S=S, gbest=gbest), open(os.path.join(HERE, "results102.json"), "w"))
    print(f"done in {time.time() - t0:.0f}s -> {os.path.join(HERE, 'results102.json')}", flush=True)
