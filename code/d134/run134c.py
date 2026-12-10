"""D134c small test: gates + commit share on the D130 screen set (Wall A, Simoens A, R110 dev screen; 386 sessions).
HARE v2 and the plain gates are read from results134.json (same code, same sessions).
Usage: OMP_NUM_THREADS=1 python3 run134c.py [processes]  ->  results134c.json, then python3 analyze134c.py"""
import sys, os, json, time
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/d134"
import importlib.util
spec = importlib.util.spec_from_file_location("run134", f"{HERE}/run134.py"); R134 = importlib.util.module_from_spec(spec); spec.loader.exec_module(R134)
import sgq134 as Q
SCREEN = {tuple(x) for x in json.load(open(f"{B}/r110/sample110.json"))["screen"]}
KEYS = sorted(k for k in R134.PEOPLE if k in SCREEN or k[0] in ("wallA", "sim1A", "sim2A"))
def J(i):
    k = KEYS[i]; p = R134.PEOPLE[k]; o = dict(w=k[0], id=k[1], n=len(p["y"]))
    for m in ("SGAq", "SGNq"): f = Q.fit_sgq(p, m); o[m] = f["bic"]; o[m + "_thr"] = f["thr"]
    return o
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); t0 = time.time(); R = []
    print(f"D134c: {len(KEYS)} sessions on {n} processes ...", flush=True)
    with Pool(n) as pool:
        for j, r in enumerate(pool.imap_unordered(J, range(len(KEYS)), chunksize=1)):
            R.append(r)
            if (j + 1) % 25 == 0 or j + 1 == len(KEYS): print(f"  {j + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    json.dump(R, open(f"{HERE}/results134c.json", "w"), default=float); print(f"done in {time.time() - t0:.0f}s; now: python3 analyze134c.py", flush=True)
