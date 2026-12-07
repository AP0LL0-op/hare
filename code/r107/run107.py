import sys, os, json, time, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r107"
for d in ("r107", "r106", "r105", "r84"): sys.path.insert(0, f"/home/claude/bc/{d}")
import data84 as D, swap107 as M, seal105 as S
P = D.load_all(); JOBS = [("dev", w, i) for w in D.SETS for i in range(len(P[w]))]
SW = S.load("A") + S.load("B"); JOBS += [("seow", "seow", i) for i in range(len(SW))]
G = {}
def person(src, w, i): return P[w][i] if src == "dev" else SW[i]
def seed(src, w, i): return 10700 + (100000 + i if src == "seow" else 1000*D.SETS.index(w) + i)
def J1(x):
    src, w, i = x; p = person(src, w, i); return dict(src=src, w=w if src == "dev" else p["w"], id=p["id"], **M.fit_all(p))
def J2(k):
    src, w, i = JOBS[k]; p = person(src, w, i); r = G["R"][k]; tb = G["best"]; g = r["PB"]["g"]; gt = float(tb.split("_")[1])
    return dict(PB=M.sim(p, r["PB"], lambda q: g, np.random.default_rng(seed(src, w, i))).tolist(), TB=M.sim(p, r[tb], lambda q: M.gtask(q, gt), np.random.default_rng(seed(src, w, i))).tolist())
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): JOBS[:] = JOBS[:2] + JOBS[-2:]
    t0 = time.time(); print(f"R107: {len(JOBS)} people x (per-person dial + 4 task-stability) boosts on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for k, r in enumerate(pool.imap(J1, JOBS, chunksize=4)):
            R.append(r)
            if (k + 1) % 200 == 0: print(f"  fits {k + 1}/{len(JOBS)}, {time.time() - t0:.0f}s", flush=True)
    tot = {f"TB_{g}": sum(r[f"TB_{g}"]["bic"] for r in R) for g in M.TG}; G["best"] = min(tot, key=tot.get); G["R"] = R; print("best variant", G["best"], "- simulating ...", flush=True)
    with Pool(n) as pool: S2 = pool.map(J2, range(len(JOBS)), chunksize=4)
    json.dump(dict(R=R, own_best=S2, best=G["best"], jobs=JOBS), open(os.path.join(HERE, "results107.json"), "w"))
    print(f"done in {time.time() - t0:.0f}s -> {os.path.join(HERE, 'results107.json')}", flush=True)
