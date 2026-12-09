"""R111 sealed test (amended Dec 8 2026 before opening: adds reported comparison models N21, M1S-h, RBO, delta rule, told-HARE T1/T2). Run ONCE:  python3 run111.py [processes]
Verifies FROZEN.txt code hashes and the data ledger, then fits the frozen GD (R110), Mish (R99) and fair Bayesian RBO-S (R104b) to every person in
McGuire 2014 (32) and Vaghi 2017 (49), simulates own-knob behavior for GD and Mish (common seeds), and stores per-trial fit differences."""
import sys, os, json, time, hashlib, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r111run/bc"; HERE = f"{B}/r111"
for line in open(f"{HERE}/FROZEN.txt"):
    if line.strip() and not line.startswith("#"):
        h, f = line.split(None, 1); f = f.strip()
        if hashlib.sha256(open(f"{B}/{f}", "rb").read()).hexdigest() != h: sys.exit(f"FROZEN code changed: {f} - abort")
print("frozen code verified", flush=True)
for d in ("r111", "r110", "r104", "r99", "r84", "d93", "r62"): sys.path.insert(0, f"{B}/{d}")
import fresh111 as FR, graded110 as G, swap99 as MS, rbos104 as RS, rbo104 as RB, swap93 as M93, delta111 as DL, n21 as N, told111 as T
PEOPLE = FR.load_mcguire() + FR.load_vaghi(); print("data hashes verified:", len(PEOPLE), "people", flush=True)
def J(i):
    p = PEOPLE[i]; o = dict(w=p["w"], id=p["id"], group=p.get("group"), n=len(p["d"]), MISH=MS.fit(p), GD=G.fit(p, "GD"), RBOS=RS.fit(p))
    o["h"] = G.W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist()
    o["sim_MISH"] = MS.sim(p, o["MISH"], np.random.default_rng(11100 + i)).tolist()
    o["sim_GD"] = G.sim(p, o["GD"], "GD", np.random.default_rng(11100 + i)).tolist()
    # amendment (Dec 8 2026, before opening): reported comparison models
    o["M1SH"] = M93.fit(p, "U"); o["RBO"] = RB.fit(p); o["DELTA"] = DL.fit(p); o["T1"] = T.fit(p, "T1"); o["T2"] = T.fit(p, "T2")
    o["N21"] = N.fit(p, starts=4, seed=i); rng = np.random.default_rng(11150 + i); w = G.Cm.wr_(p)
    o["sim_N21"] = np.nanmean([G.W.profile4(p["d"], np.asarray(w(N.simY(p, o["N21"], rng)), float), p["sig"], p["ctx"]) for _ in range(20)], 0).tolist()
    ln = N.loglik(np.array(o["N21"]["x"]), o["N21"]["fit"], N.prep(p), float(p["rng"]))
    lm, z = G.trial_ll(p, o["MISH"], "MISH"); lg, _ = G.trial_ll(p, o["GD"], "GD"); o["dll"] = (lg - lm).tolist(); o["dll_n21_gd"] = (ln - lg).tolist(); o["z"] = z.tolist()
    return o
if __name__ == "__main__":
    out = f"{HERE}/results111.json"
    if os.path.exists(out) and not os.environ.get("SMOKE"): sys.exit("results111.json exists: the sealed data has already been opened once. Not re-running.")
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2); idx = list(range(len(PEOPLE)))
    if os.environ.get("SMOKE"): sys.exit("No smoke test on sealed data (pre-registration). Use the development smoke test in R110.")
    t0 = time.time(); print(f"R111: {len(idx)} people x (GD, Mish, RBO-S) on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for k, r in enumerate(pool.imap(J, idx, chunksize=1)):
            R.append(r)
            if (k + 1) % 10 == 0: print(f"  {k + 1}/{len(idx)}, {time.time() - t0:.0f}s", flush=True)
    json.dump(dict(R=R, opened=time.strftime("%Y-%m-%d %H:%M:%S")), open(out, "w"))
    print(f"done in {time.time() - t0:.0f}s -> results111.json; now run: python3 analyze111.py", flush=True)
