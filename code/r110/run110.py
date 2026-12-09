"""R110 runner. Usage:  python3 run110.py screen [processes]   then (only if the screen passes)  python3 run110.py confirm [processes]
screen  = the 284 people in sample110.json (20%): fits Mish (integrity check vs stored fits), GD and GR; sims + per-trial fit for the best variant.
confirm = the other 1,116 people: Mish + the variant chosen on the screen only (no re-selection)."""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r110"
for d in ("r110", "r105", "r99", "r84"): sys.path.insert(0, f"{B}/{d}")
import data84 as D, graded110 as G, swap99 as MS, seal105 as S
PHASE = sys.argv[1] if len(sys.argv) > 1 else "screen"
P = D.load_all(); PEOPLE = {(w, p["id"]): p for w in D.SETS for p in P[w]}
for h in "AB":
    for p in S.load(h): PEOPLE[(p["w"], p["id"])] = p
SCREEN = [tuple(x) for x in json.load(open(f"{HERE}/sample110.json"))["screen"]]
if PHASE == "screen": KEYS, VARS = SCREEN, list(G.VARIANTS)
else:
    s = json.load(open(f"{HERE}/summary110_screen.json"))
    if not s["screen_pass"]: sys.exit("Screen did not pass: the pre-registration says no confirmation run.")
    KEYS = sorted(set(PEOPLE) - set(SCREEN)); VARS = [s["best"]]
def seed(k): return 11000 + sorted(PEOPLE).index(k)
def J(k):
    p = PEOPLE[k]; o = dict(w=k[0], id=k[1], MISH=MS.fit(p))
    for v in VARS: o[v] = G.fit(p, v)
    return o
def J2(x):
    k, best, o = x; p = PEOPLE[k]; out = dict(w=k[0], id=k[1], h=G.W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    out["sim_MISH"] = MS.sim(p, o["MISH"], np.random.default_rng(seed(k))).tolist()
    out["sim_BEST"] = G.sim(p, o[best], best, np.random.default_rng(seed(k))).tolist()
    lm, z = G.trial_ll(p, o["MISH"], "MISH"); lb, _ = G.trial_ll(p, o[best], best)
    out["dll"] = (lb - lm).tolist(); out["z"] = z.tolist(); return out
if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): KEYS = KEYS[:2] + KEYS[-2:]
    t0 = time.time(); print(f"R110 {PHASE}: {len(KEYS)} people x (Mish + {', '.join(VARS)}) on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for i, r in enumerate(pool.imap(J, KEYS, chunksize=2)):
            R.append(r)
            if (i + 1) % 50 == 0: print(f"  fits {i + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    tot = {v: sum(r[v]["bic"] for r in R) for v in VARS}; best = min(tot, key=tot.get)
    print("summed BIC:", {k: round(v) for k, v in tot.items()}, "| Mish", round(sum(r["MISH"]["bic"] for r in R)), "| best variant:", best, flush=True)
    with Pool(n) as pool: R2 = pool.map(J2, [(k, best, r) for k, r in zip(KEYS, R)], chunksize=2)
    tag = PHASE + ("_smoke" if os.environ.get("SMOKE") else "")
    json.dump(dict(phase=PHASE, best=best, R=R, R2=R2), open(f"{HERE}/results110_{tag}.json", "w"))
    print(f"done in {time.time() - t0:.0f}s -> results110_{tag}.json; now run: python3 analyze110.py {PHASE}", flush=True)
