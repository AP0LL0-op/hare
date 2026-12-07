import sys, os, json, time, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r99"; sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap99 as M
P = D.load_all(); SETS = D.SETS
def J(x):
    w, i = x; p = P[w][i]; f = M.fit(p); rng = np.random.default_rng(9600 + 1000*SETS.index(w) + i)
    return dict(w=w, id=p["id"], AS2=f, own_AS2=M.sim(p, f, rng).tolist())
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); jobs = [(w, i) for w in SETS for i in range(len(P[w]))]
    if os.environ.get("SMOKE"): jobs = jobs[:2]
    t0 = time.time(); print(f"R99: {len(jobs)} people on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for k, r in enumerate(pool.imap_unordered(J, jobs, chunksize=4)):
            R.append(r)
            if (k + 1) % 50 == 0: print(f"  {k + 1}/{len(jobs)} done, {time.time() - t0:.0f}s", flush=True)
    json.dump(R, open(os.path.join(HERE, "results99.json"), "w")); print(f"done in {time.time() - t0:.0f}s -> {os.path.join(HERE, 'results99.json')}", flush=True)
