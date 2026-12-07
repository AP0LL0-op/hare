import sys, os, json, time, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r106"
for d in ("r106", "r105", "r84"): sys.path.insert(0, f"/home/claude/bc/{d}")
import data84 as D, swap106 as M, seal105 as S
P = D.load_all(); JOBS = [("dev", w, i) for w in D.SETS for i in range(len(P[w]))]
SW = S.load("A") + S.load("B"); JOBS += [("seow", "seow", i) for i in range(len(SW))]
G = {}
def person(src, w, i): return P[w][i] if src == "dev" else SW[i]
def seed(src, w, i): return 10600 + (100000 + i if src == "seow" else 1000*D.SETS.index(w) + i)
def J1(x):
    src, w, i = x; p = person(src, w, i); return dict(src=src, w=w if src == "dev" else p["w"], id=p["id"], **{v: M.fit(p, v) for v in M.V})
def J2(k):
    src, w, i = JOBS[k]; p = person(src, w, i); return M.sim(p, G["R"][k][G["best"]], G["best"], np.random.default_rng(seed(src, w, i))).tolist()
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): JOBS[:] = JOBS[:2] + JOBS[-2:]
    t0 = time.time(); print(f"R106: {len(JOBS)} people x {len(M.V)} post-reset variants on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for k, r in enumerate(pool.imap(J1, JOBS, chunksize=4)):
            R.append(r)
            if (k + 1) % 200 == 0: print(f"  fits {k + 1}/{len(JOBS)}, {time.time() - t0:.0f}s", flush=True)
    tot = {v: sum(r[v]["bic"] for r in R) for v in M.V}; G["best"] = min(tot, key=tot.get); G["R"] = R; print("best variant", G["best"], "- simulating ...", flush=True)
    with Pool(n) as pool: S2 = pool.map(J2, range(len(JOBS)), chunksize=4)
    json.dump(dict(R=R, own_best=S2, best=G["best"], jobs=JOBS), open(os.path.join(HERE, "results106.json"), "w"))
    print(f"done in {time.time() - t0:.0f}s -> {os.path.join(HERE, 'results106.json')}", flush=True)
