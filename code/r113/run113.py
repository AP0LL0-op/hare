"""R113 (exploratory): fit told-HARE T1 and T2 to the 1,400 development people.  Usage (from r110run/bc/r113): python3 run113.py [processes]"""
import sys, os, json, time
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r113"
for d in ("r113", "r110", "r105", "r84"): sys.path.insert(0, f"{B}/{d}")
import data84 as D, seal105 as S, told113 as T
P = D.load_all(); PEOPLE = {(w, p["id"]): p for w in D.SETS for p in P[w]}
for h in "AB":
    for p in S.load(h): PEOPLE[(p["w"], p["id"])] = p
KEYS = sorted(PEOPLE)
def J(k): p = PEOPLE[k]; return dict(w=k[0], id=k[1], T1=T.fit(p, "T1"), T2=T.fit(p, "T2"))
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); keys = KEYS[:2] + KEYS[-2:] if os.environ.get("SMOKE") else KEYS
    t0 = time.time(); print(f"R113: told-HARE T1/T2, {len(keys)} people, {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for j, r in enumerate(pool.imap_unordered(J, keys, chunksize=4)):
            R.append(r)
            if (j + 1) % 200 == 0: print(f"  {j + 1}/{len(keys)}, {time.time() - t0:.0f}s", flush=True)
    tag = "_smoke" if os.environ.get("SMOKE") else ""
    json.dump(R, open(f"{HERE}/results113{tag}.json", "w")); print(f"done in {time.time() - t0:.0f}s; now: python3 analyze113.py", flush=True)
