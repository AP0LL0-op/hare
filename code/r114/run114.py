"""R114 runner.  python3 run114.py screen [processes]   then, only if the screen passes:   python3 run114.py confirm [processes]
screen  = 284 people (20%, sample114.json): fits PA, PB, PC; best variant gets sims + per-trial fit vs GD and vs N21.
confirm = the other 1,116: the screen's best variant only (no re-selection). GD and N21 fits are the stored R110 / R112 fits."""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r114"
for d in ("r114", "r112", "r110", "r105", "r99", "r84"): sys.path.insert(0, f"{B}/{d}")
import data84 as D, ph114 as PH, graded110 as G, seal105 as S, n21 as N
PHASE = sys.argv[1] if len(sys.argv) > 1 else "screen"
P = D.load_all(); PEOPLE = {(w, p["id"]): p for w in D.SETS for p in P[w]}
for h in "AB":
    for p in S.load(h): PEOPLE[(p["w"], p["id"])] = p
GD = {}; GDsim = {}
for ph in ("screen", "confirm"):
    X = json.load(open(f"{B}/r110/results110_{ph}.json"))
    for r in X["R"]: GD[(r["w"], r["id"])] = r["GD"]
N21 = {(r["w"], r["id"]): r["N21"] for r in json.load(open(f"{B}/r112/results112.json"))}
SCREEN = [tuple(x) for x in json.load(open(f"{HERE}/sample114.json"))["screen"]]
if PHASE == "screen": KEYS, VARS = SCREEN, list(PH.VARIANTS)
else:
    s = json.load(open(f"{HERE}/summary114_screen.json"))
    if not s["screen_pass"]: sys.exit("Screen did not pass: no confirmation run (pre-registration).")
    KEYS = sorted(set(PEOPLE) - set(SCREEN)); VARS = [s["best"]]
ALL = sorted(PEOPLE)
def J(k):
    p = PEOPLE[k]; o = dict(w=k[0], id=k[1], GD=GD[k]["bic"], N21=N21[k]["bic"])
    for v in VARS: o[v] = PH.fit(p, v)
    return o
def J2(x):
    k, best, o = x; p = PEOPLE[k]; sd = 11400 + ALL.index(k)
    out = dict(w=k[0], id=k[1], h=G.W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    out["sim_GD"] = G.sim(p, GD[k], "GD", np.random.default_rng(sd)).tolist()
    out["sim_BEST"] = PH.sim(p, o[best], best, np.random.default_rng(sd)).tolist()
    lb, z = PH.trial_ll(p, o[best], best); lg, _ = G.trial_ll(p, GD[k], "GD")
    ln = N.loglik(np.array(N21[k]["x"]), N21[k]["fit"], N.prep(p), float(p["rng"]))
    out["dll_vs_GD"] = (lb - lg).tolist(); out["dll_vs_N21"] = (lb - ln).tolist(); out["z"] = z.tolist(); return out
if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): KEYS = KEYS[:2] + KEYS[-2:]
    t0 = time.time(); print(f"R114 {PHASE}: {len(KEYS)} people x ({', '.join(VARS)}) on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for i, r in enumerate(pool.imap(J, KEYS, chunksize=2)):
            R.append(r)
            if (i + 1) % 50 == 0: print(f"  fits {i + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    tot = {v: sum(r[v]["bic"] for r in R) for v in VARS}; best = min(tot, key=tot.get)
    print("summed BIC:", {k: round(v) for k, v in tot.items()}, "| GD", round(sum(r["GD"] for r in R)), "| best:", best, flush=True)
    with Pool(n) as pool: R2 = pool.map(J2, [(k, best, r) for k, r in zip(KEYS, R)], chunksize=2)
    tag = PHASE + ("_smoke" if os.environ.get("SMOKE") else "")
    json.dump(dict(phase=PHASE, best=best, R=R, R2=R2), open(f"{HERE}/results114_{tag}.json", "w"))
    print(f"done in {time.time() - t0:.0f}s -> results114_{tag}.json; now: python3 analyze114.py {PHASE}", flush=True)
