"""D134 (exploratory): HARE v2 (H6) vs SIAS-style hard surprise gates (sg134.py) on all opened data:
the R126 set (dev 1,400 sessions + Wall A/B + Simoens A/B + McGuire + Vaghi = 1,685) plus Foucault & Meyniel splits A and B (77; B was opened
once in R133 and is now spent). Split C stays sealed and is never loaded here.
Usage: OMP_NUM_THREADS=1 python3 run134.py [processes]       (SMOKE=1 for 3 people)
Writes results134.json; then python3 analyze134.py"""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/d134"
for d in ("r122", "r116", "r115", "r110", "r105", "r99", "r84"): sys.path.insert(0, f"{B}/{d}")
sys.path.insert(0, HERE); sys.path.insert(0, f"{B}/fm24")
import sg134 as S
H = S.H
import data84 as D, seal105 as SE, wall116 as WL, simoens122 as SM, fm24_133 as FM
PEOPLE = {}
for w, L in D.load_all().items():
    for p in L: PEOPLE[(w, p["id"])] = p
for h in "AB":
    for p in SE.load(h): PEOPLE[(p["w"], p["id"])] = p
    for p in WL.load(h): PEOPLE[("wall" + h, p["id"])] = p
    for p in SM.load(h): PEOPLE[(p["w"], p["id"])] = p
sys.path.insert(0, "/home/apollo/biological computing/r111run/bc/r111"); import fresh111 as FR
for p in FR.load_mcguire(): PEOPLE[("mcguire", p["id"])] = p
for p in FR.load_vaghi(): PEOPLE[(p.get("w", "vaghi"), p["id"])] = p
for h in "AB":
    for p in FM.load(h): PEOPLE[("fm24" + h, p["id"])] = p
KEYS = sorted(PEOPLE)
if os.environ.get("SMOKE"): KEYS = KEYS[:3]
def J(i):
    k = KEYS[i]; p = PEOPLE[k]; o = dict(w=k[0], id=k[1], n=len(p["y"]))
    o["H6"] = S.M6.fit_hare6(p)["bic"]
    for m in ("SGF", "SGA", "SGN"):
        f = S.fit_sg(p, m); o[m] = f["bic"]; o[m + "_thr"] = f["thr"]; o[m + "_gate"] = f["gate_rate"]
    return o
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); t0 = time.time(); R = []
    print(f"D134: {len(KEYS)} sessions on {n} processes ...", flush=True)
    with Pool(n) as pool:
        for j, r in enumerate(pool.imap_unordered(J, range(len(KEYS)), chunksize=1)):
            R.append(r)
            if (j + 1) % 25 == 0 or j + 1 == len(KEYS): print(f"  {j + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    out = f"{HERE}/results134{'_smoke' if os.environ.get('SMOKE') else ''}.json"
    json.dump(R, open(out, "w"), default=float); print(f"done in {time.time() - t0:.0f}s -> {out}; now: python3 analyze134.py", flush=True)
