"""R116: Wall & Cooper helicopter data, harmonized (discrete-zero) scoring.
python3 run116.py A [processes]  -> half A pipeline check (exploration half; done in the cloud before freezing)
python3 run116.py B [processes]  -> sealed half B, ONCE (verifies FROZEN.txt and the half-B hash; refuses a second run)"""
import sys, os, json, time, hashlib, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r116"
HALF = sys.argv[1] if len(sys.argv) > 1 else "A"
if HALF == "B":
    for line in open(f"{HERE}/FROZEN.txt"):
        if line.strip() and not line.startswith("#"):
            h, f = line.split(None, 1); f = f.strip()
            if hashlib.sha256(open(f"{B}/{f}", "rb").read()).hexdigest() != h: sys.exit(f"FROZEN code changed: {f} - abort")
    print("frozen code verified", flush=True)
for d in ("r116", "r115", "r84"): sys.path.insert(0, f"{B}/{d}")
import wall116 as WL, harm115 as H
G, MS, N = H.G, H.MS, H.N
PEOPLE = WL.load(HALF)
def trial_gd(p, k):
    a = k["a"]; sh, qt, r = H.M.learn(p, a); at = H.G.rate(a, qt, r, "GD")
    return H.lik_hare(p, sh, qt, r, at, k["c"])[k["pi0"]][list(H.TP).index(k["th"]), list(H.F0).index(k["floor"])], np.abs(p["d"])/sh
def J(i):
    p = PEOPLE[i]; o = dict(w=p["w"], id=p["id"], n=len(p["y"]), n_zero=int((p["y"] == 0).sum()))
    for m, f in H.MODELS.items(): o[m] = f(p) if m != "N21" else H.fit_n21(p, seed=i)
    rng = lambda: np.random.default_rng(11600 + i); w = G.Cm.wr_(p)
    o["h"] = G.W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist()
    o["sim_GD"] = G.sim(p, o["GD"], "GD", rng()).tolist(); o["sim_MISH"] = MS.sim(p, o["MISH"], rng()).tolist()
    r2 = rng(); o["sim_N21"] = np.nanmean([G.W.profile4(p["d"], np.asarray(w(N.simY(p, o["N21"], r2)), float), p["sig"], p["ctx"]) for _ in range(20)], 0).tolist()
    lg, z = trial_gd(p, o["GD"]); ln = H.n21_loglik_discrete(np.array(o["N21"]["x"]), o["N21"]["fit"], N.prep(p), float(p["rng"]))
    o["dll_gd_n21"] = (lg - ln).tolist(); o["z"] = z.tolist(); o["ctx"] = list(p["ctx"])
    return o
if __name__ == "__main__":
    out = f"{HERE}/results116_{HALF}.json"
    if HALF == "B" and os.path.exists(out): sys.exit("results116_B.json exists: half B has already been opened once. Not re-running.")
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    t0 = time.time(); print(f"R116 half {HALF}: {len(PEOPLE)} people x {len(H.MODELS)} models on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for j, r in enumerate(pool.imap_unordered(J, range(len(PEOPLE)), chunksize=1)):
            R.append(r)
            if (j + 1) % 10 == 0: print(f"  {j + 1}/{len(PEOPLE)}, {time.time() - t0:.0f}s", flush=True)
    json.dump(dict(R=R, opened=time.strftime("%Y-%m-%d %H:%M:%S")), open(out, "w")); print(f"done in {time.time() - t0:.0f}s -> {out}; now: python3 analyze116.py {HALF}", flush=True)
