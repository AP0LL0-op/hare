"""R112: fit the Nassar et al. 2021 model (N21, n21.py) to the 1,400 development people, validate it, and compare it with graded HARE (GD, R110).
Usage (from r110run/bc/r112):  python3 run112.py [processes]
Uses the R110 package's data and its stored fits: GD from results110_screen.json + results110_confirm.json."""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r112"
for d in ("r112", "r110", "r105", "r99", "r84"): sys.path.insert(0, f"{B}/{d}")
import data84 as D, graded110 as G, seal105 as S, n21 as N
P = D.load_all(); PEOPLE = {(w, p["id"]): p for w in D.SETS for p in P[w]}
for h in "AB":
    for p in S.load(h): PEOPLE[(p["w"], p["id"])] = p
KEYS = sorted(PEOPLE)
GD = {}
for ph in ("screen", "confirm"):
    for r in json.load(open(f"{B}/r110/results110_{ph}.json"))["R"]: GD[(r["w"], r["id"])] = r["GD"]
assert set(GD) == set(KEYS), "GD fits missing for some people"
SUB = set(map(tuple, np.array(KEYS, dtype=object)[np.random.default_rng(112).choice(len(KEYS), 200, replace=False)].tolist()))
def gd_simY(p, k, rng):
    a = k["a"]; sh, qt, r = G.M.learn(p, a); d = p["d"]; n = len(d); w = G.Cm.wr_(p); Dp = qt*r; at = G.rate(a, qt, r, "GD")
    dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = at*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((k["c"]*u)**2 + p["z0"]**2)
    ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < Dp, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
    return np.asarray(w(np.where(rng.random(n) < k["pi0"], 0., y)), float)
def J(k):
    p = PEOPLE[k]; i = KEYS.index(k); rng = np.random.default_rng(11200 + i); w = G.Cm.wr_(p)
    f = N.fit(p, starts=4, seed=i); o = dict(w=k[0], id=k[1], N21=f, GD_bic=GD[k]["bic"])
    # behavior: own-knob simulations (20 reps), profile as in all rounds
    sims = [np.asarray(w(N.simY(p, f, rng)), float) for _ in range(20)]
    o["h"] = G.W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist()
    o["sim_N21"] = np.nanmean([G.W.profile4(p["d"], y, p["sig"], p["ctx"]) for y in sims], 0).tolist()
    # parameter recovery: refit N21 to one simulated data set
    q = dict(p); q["y"] = sims[0]; o["rec"] = N.fit(q, starts=4, seed=i + 7)
    # mechanism: per-trial fit difference N21 - GD by surprise size
    ln = N.loglik(np.array(f["x"]), f["fit"], N.prep(p), float(p["rng"])); lg, z = G.trial_ll(p, GD[k], "GD"); o["dll"] = (ln - lg).tolist(); o["z"] = z.tolist()
    if k in SUB:   # model recovery
        o["mr_n21_data"] = dict(N21=o["rec"]["bic"], GD=G.fit(q, "GD")["bic"])
        q2 = dict(p); q2["y"] = gd_simY(p, GD[k], rng); o["mr_gd_data"] = dict(N21=N.fit(q2, starts=4, seed=i + 11)["bic"], GD=G.fit(q2, "GD")["bic"])
    return o
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); keys = KEYS
    if os.environ.get("SMOKE"): keys = [k for k in KEYS if k in SUB][:2] + KEYS[-2:]
    t0 = time.time(); print(f"R112: N21 fits + validation, {len(keys)} people, {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for j, r in enumerate(pool.imap_unordered(J, keys, chunksize=2)):
            R.append(r)
            if (j + 1) % 100 == 0: print(f"  {j + 1}/{len(keys)}, {time.time() - t0:.0f}s", flush=True)
    tag = "_smoke" if os.environ.get("SMOKE") else ""
    json.dump(R, open(f"{HERE}/results112{tag}.json", "w")); print(f"done in {time.time() - t0:.0f}s -> results112{tag}.json; now: python3 analyze112.py", flush=True)
