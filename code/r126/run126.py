"""R126 (exploratory, all data already opened): does HARE beat or match the comparison models with and without the true noise level?
Noise-AWARE versions (told the true outcome SD per trial) are the stored harmonized fits: GD/T1/RBOS/N21 from R115 (dev 1,400; McGuire+Vaghi),
R116 (Wall A+B), R122 (Simoens A+B; T1 computed here). Noise-BLIND versions are fitted here:
  RBOS-blind: sig replaced by one constant s0 = range/20; its noise-scale grid k (absolute: .1..3.3 x s0, 10 values) absorbs the level -> same 6 params.
  N21-blind : nn replaced by s0 and its own 'log noiseScale' parameter (index 6, fixed at 0 in bin_2CE) freed in [-3, 3] -> k + 1 params.
HARE GD is always blind (learns its noise). HARE T1 = told the true SD (R113). Scoring harmonized (R115). GD is refit as a data-identity check.
Usage: OMP_NUM_THREADS=1 python run126.py [procs]"""
import sys, os, json, time, math, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r126"
for d in ("r122", "r116", "r115", "r110", "r105", "r99", "r84"): sys.path.insert(0, f"{B}/{d}")
import harm115 as H, data84 as D, seal105 as S, wall116 as WL, simoens122 as SM
N, RS = H.N, H.RS
from scipy.optimize import minimize
PEOPLE = {}
for w, L in D.load_all().items():
    for p in L: PEOPLE[(w, p["id"])] = p
for h in "AB":
    for p in S.load(h): PEOPLE[(p["w"], p["id"])] = p
    for p in WL.load(h): PEOPLE[("wall" + h, p["id"])] = p
    for p in SM.load(h): PEOPLE[(p["w"], p["id"])] = p
sys.path.insert(0, "/home/apollo/biological computing/r111run/bc/r111"); import fresh111 as FR
for p in FR.load_mcguire(): PEOPLE[("mcguire", p["id"])] = p
for p in FR.load_vaghi(): PEOPLE[(p.get("w", "vaghi"), p["id"])] = p
KG_B = (.1, .15, .2, .3, .45, .65, 1., 1.5, 2.2, 3.3)
def blind(p): s0 = float(p["rng"])/20.; q = dict(p); q["sig"] = np.full(len(p["d"]), s0); return q
def fit_rbos_blind(p):
    old = RS.KG; RS.KG = KG_B
    try: return H.fit_rbos(blind(p))
    finally: RS.KG = old
def fit_n21_blind(p, starts=4, seed=0):
    q = blind(p); Dd = N.prep(q); space = float(p["rng"]); base = N.FIT_ALL if Dd["isOdd"].any() else N.FIT_CP; fs = sorted(base + [6])
    lb, ub = N.LB[fs], np.minimum(N.UB[fs], 1e3); rng = np.random.default_rng(seed); best = None
    x0s = [np.array([N.PRIOR_MEAN.get(i, 0.) for i in fs])] + [lb + rng.random(len(fs))*(ub - lb) for _ in range(starts)]
    for x0 in x0s:
        x0 = np.clip(x0, lb + 1e-6, ub - 1e-6)
        r = minimize(lambda x: -H.n21_loglik_discrete(x, fs, Dd, space).sum(), x0, method="L-BFGS-B", bounds=list(zip(lb, ub)), options=dict(maxiter=2000))
        if best is None or r.fun < best.fun: best = r
    n = len(Dd["UP"]); return dict(bic=float(2*best.fun + len(fs)*math.log(n)), k=len(fs), noise_scale=float(math.exp(best.x[fs.index(6)])), s0=float(p["rng"])/20.)
KEYS = sorted(PEOPLE)
def J(i):
    k = KEYS[i]; p = PEOPLE[k]; o = dict(w=k[0], id=k[1], n=len(p["y"]))
    o["GD"] = H.fit_gd(p)["bic"]; o["RBOSB"] = fit_rbos_blind(p)["bic"]; nb = fit_n21_blind(p, seed=i); o["N21B"] = nb["bic"]; o["n21_noise"] = nb["noise_scale"]*nb["s0"]
    if k[0].startswith("sim"): o["T1"] = H.fit_gd(p, "T1")["bic"]
    o["true_sd_median"] = float(np.median(p["sig"])); return o
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): KEYS = KEYS[:2] + KEYS[-2:]
    t0 = time.time(); print(f"R126: {len(KEYS)} people on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for j, r in enumerate(pool.imap_unordered(J, range(len(KEYS)), chunksize=1)):
            R.append(r)
            if (j + 1) % 50 == 0: print(f"  {j + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    tag = "_smoke" if os.environ.get("SMOKE") else ""
    json.dump(R, open(f"{HERE}/results126{tag}.json", "w")); print(f"done in {time.time() - t0:.0f}s; now: python analyze126.py", flush=True)
