"""D118 runner (exploratory; no sealed data). Usage:
  OMP_NUM_THREADS=1 python run118.py screen [procs]   -> Wall & Cooper half A (51) + R110 20% dev screen sample (284), all variants
  OMP_NUM_THREADS=1 python run118.py confirm [procs]  -> the other 1,116 dev people: MISH, GD + the screen winner only (no re-selection)
Selection rule (fixed before running): winner = variant with the lowest summed BIC - GD over the whole screen (Wall A + dev screen).
Confirm runs only if the winner beats GD on the screen in total AND on both parts separately."""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/d118"
for d in ("d118", "r116", "r110", "r105", "r99", "r84"): sys.path.insert(0, f"{B}/{d}")
import model118 as M, data84 as D, seal105 as S, wall116 as WL
PHASE = sys.argv[1] if len(sys.argv) > 1 else "screen"
P = D.load_all(); PEOPLE = {(w, p["id"]): p for w in D.SETS for p in P[w]}
for h in "AB":
    for p in S.load(h): PEOPLE[(p["w"], p["id"])] = p
for p in WL.load("A"): PEOPLE[("wallA", p["id"])] = p
DEVSCREEN = [tuple(x) for x in json.load(open(f"{B}/r110/sample110.json"))["screen"]]
WALL = [k for k in PEOPLE if k[0] == "wallA"]
if PHASE == "screen": KEYS, VARS = WALL + DEVSCREEN, list(M.VARIANTS)
else:
    s = json.load(open(f"{HERE}/summary118_screen.json"))
    if not s["confirm_ok"]: sys.exit("Screen winner did not beat GD on both parts: no confirmation run (rule fixed in advance).")
    KEYS = sorted(set(PEOPLE) - set(DEVSCREEN) - set(WALL)); VARS = ["MISH", "GD", s["winner"]]
def J(k):
    p = PEOPLE[k]; return dict(w=k[0], id=k[1], n=len(p["y"]), **{v: M.fit(p, v)["bic"] for v in VARS})
def summ(R, vs):
    out = {}
    for v in vs:
        d = np.array([r[v] - r["GD"] for r in R]); m = np.array([r[v] - r["MISH"] for r in R])
        out[v] = dict(vsGD=float(d.sum()), better_GD=int((d < 0).sum()), vsMISH=float(m.sum()), better_MISH=int((m < 0).sum()), n=len(R))
    return out
if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): KEYS = KEYS[:2] + KEYS[-2:]
    t0 = time.time(); print(f"D118 {PHASE}: {len(KEYS)} people x {len(VARS)} variants on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for i, r in enumerate(pool.imap_unordered(J, KEYS, chunksize=1)):
            R.append(r)
            if (i + 1) % 25 == 0: print(f"  {i + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    tag = "_smoke" if os.environ.get("SMOKE") else ""
    json.dump(R, open(f"{HERE}/results118_{PHASE}{tag}.json", "w"))
    parts = {"wallA": [r for r in R if r["w"] == "wallA"], "dev": [r for r in R if r["w"] != "wallA"]}
    summ_all = {"all": summ(R, VARS), **{k: summ(v, VARS) for k, v in parts.items() if v}}
    summ_all["by_dataset_vsGD"] = {w: {v: float(sum(r[v] - r["GD"] for r in R if r["w"] == w)) for v in VARS} for w in sorted(set(r["w"] for r in R))}
    if PHASE == "screen":
        tot = {v: summ_all["all"][v]["vsGD"] for v in VARS if v not in ("MISH", "GD")}; win = min(tot, key=tot.get)
        ok = tot[win] < 0 and all(summ_all[k][win]["vsGD"] < 0 for k in parts if parts[k])
        summ_all.update(winner=win, confirm_ok=bool(ok))
    json.dump(summ_all, open(f"{HERE}/summary118_{PHASE}{tag}.json", "w"), indent=1)
    print(f"\nDone in {time.time() - t0:.0f}s. Sum of BIC differences (negative = better):")
    for k in ("wallA", "dev", "all"):
        if k in summ_all:
            print(f" {k}:"); [print(f"   {v:5s} vs GD {s['vsGD']:+8.0f} ({s['better_GD']}/{s['n']})   vs Mish {s['vsMISH']:+8.0f}") for v, s in summ_all[k].items()]
    if PHASE == "screen": print(f"\nWinner: {summ_all['winner']} | confirm allowed: {summ_all['confirm_ok']}")
