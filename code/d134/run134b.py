"""D134b: noisy SIAS-style adaptive gate (sgs134.py) on the same sessions as run134.py (reuses its loader). Merge with results134.json in
analyze134b.py.  Usage: OMP_NUM_THREADS=1 python3 run134b.py [processes]"""
import sys, os, json, time
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/d134"
sys.argv = [sys.argv[0]] + sys.argv[1:]
import importlib.util
spec = importlib.util.spec_from_file_location("run134", f"{HERE}/run134.py"); R134 = importlib.util.module_from_spec(spec); spec.loader.exec_module(R134)
import sgs134 as G
KEYS, PEOPLE = R134.KEYS, R134.PEOPLE
def J(i):
    k = KEYS[i]; p = PEOPLE[k]; f = G.fit_sgs(p)
    return dict(w=k[0], id=k[1], n=len(p["y"]), SGAS=f["bic"], SGAS_alpha=f["alpha"], SGAS_w=f["w"], SGAS_gate=f["mean_g"])
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); t0 = time.time(); R = []
    print(f"D134b: {len(KEYS)} sessions on {n} processes ...", flush=True)
    with Pool(n) as pool:
        for j, r in enumerate(pool.imap_unordered(J, range(len(KEYS)), chunksize=1)):
            R.append(r)
            if (j + 1) % 25 == 0 or j + 1 == len(KEYS): print(f"  {j + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    out = f"{HERE}/results134b{'_smoke' if os.environ.get('SMOKE') else ''}.json"
    json.dump(R, open(out, "w"), default=float); print(f"done in {time.time() - t0:.0f}s -> {out}; now: python3 analyze134b.py", flush=True)
