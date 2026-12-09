"""D130 (exploratory): jumpiness = how readily HARE calls something a change. One number k scales the noise level HARE assumes when it judges
surprise (change detection only): the surprise tests use variance (k*s)^2 instead of s^2. k < 1: small misses already look like changes, so the
exact jump fires often and copying emerges (D128 copiers copy more after bigger misses, with a very low bar). k > 1: rarely calls a change.
k = 1 is GD exactly. Hold rule, move scatter, noise learning, graded rate (GD) and scoring (harmonized) unchanged.
Scored two ways from the same fits: per-person k (6th knob, penalty ln n) and one shared k (chosen on the screen).
Usage: OMP_NUM_THREADS=1 python run130.py screen [procs]   -> Wall A + Simoens A + R110 dev screen (386)
       OMP_NUM_THREADS=1 python run130.py confirm [procs]  -> other 1,116 dev people (shared k fixed from the screen; per-person refit)"""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/d130"
for d in ("r122", "r116", "r115", "r110", "r105", "r99", "r84"): sys.path.insert(0, f"{B}/{d}")
import harm115 as H, data84 as D, seal105 as S, wall116 as WL, simoens122 as SM
M95 = sys.modules[H.M.learn.__module__]; N_, W = M95.N, M95.W
KG = (.25, .33, .45, .6, .8, 1.3, 1.7)
def learn_k(p, a, k):
    d, U, n = p["d"], p["U"], len(p["d"]); sh = np.empty(n); qt = np.empty(n); r_ = np.empty(n); k2 = k*k
    wr = W.F5.wrap if p["circ"] else (lambda z: z); Nz = N_.Noise(); rs = 0.; prev = None; cq = [0., 0.]
    for t in range(n):
        Hh = (rs + 1)/(t + 2)
        if prev is not None: W.fade_add(cq, prev[0], prev[1])
        qt[t] = W.frac(cq)
        if Nz.ready():
            s2, nu = Nz.pred(a); S_ = Nz.A/Nz.B
            gt = N_.tpdf(d[t], s2*k2, nu); gg = np.exp(-.5*d[t]**2/(S_*k2))/np.sqrt(2*np.pi*S_*k2)
            rt = Hh*U/(Hh*U + (1 - Hh)*gt); rg = Hh*U/(Hh*U + (1 - Hh)*gg); sh[t] = Nz.sh(a)
        else: rt = rg = 0.; sh[t] = np.nan
        r_[t] = rg
        prev = (rg, (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t]) if (p["hasnext"][t] and np.isfinite(sh[t])) else None
        Nz.update(d[t], 1 - rt); rs += rg
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    return sh, qt, r_
PHASE = sys.argv[1] if len(sys.argv) > 1 else "screen"
P = D.load_all(); PEOPLE = {(w, p["id"]): p for w in D.SETS for p in P[w]}
for h in "AB":
    for p in S.load(h): PEOPLE[(p["w"], p["id"])] = p
for p in WL.load("A"): PEOPLE[("wallA", p["id"])] = p
for p in SM.load("A"): PEOPLE[(p["w"], p["id"])] = p
DEVSCREEN = [tuple(x) for x in json.load(open(f"{B}/r110/sample110.json"))["screen"]]
OPEN = [k for k in PEOPLE if k[0] in ("wallA", "sim1A", "sim2A")]
KEYS = OPEN + DEVSCREEN if PHASE == "screen" else sorted(set(PEOPLE) - set(DEVSCREEN) - set(OPEN))
def copier(p):
    d, y = p["d"], p["y"]; m = np.abs(d) > 1e-9; r = y[m]/d[m]; return bool(np.mean((r >= .9) & (r <= 1.1)) > .4)
def J(key):
    p = PEOPLE[key]; out = dict(w=key[0], id=key[1], n=len(p["y"]), copier=copier(p), GD=H.fit_gd(p)["bic"], K=[])
    for k in KG:
        def gen():
            for a in H.A:
                sh, qt, r = learn_k(p, a, k); at = H.G.rate(a, qt, r, "GD")
                for c in H.CG: yield dict(a=float(a), c=c), H.lik_hare(p, sh, qt, r, at, c)
        out["K"].append(H._best(p, gen(), 5)["bic"])
    return out
def analyze(R, shared=None):
    tot = np.array([sum(r["K"][j] - r["GD"] for r in R) for j in range(len(KG))])
    if shared is None: j = int(np.argmin(tot)); dsh = float(tot[j] + np.log(sum(r["n"] for r in R)))
    else: j = KG.index(shared); dsh = float(tot[j])
    pp = lambda rs: float(sum(min([r["GD"]] + r["K"]) + np.log(r["n"]) - r["GD"] for r in rs))
    best = [(["1.0"] + [str(x) for x in KG])[int(np.argmin([r["GD"]] + r["K"]))] for r in R]
    return dict(n=len(R), k=KG[j], shared=dsh, better=int(sum(r["K"][j] < r["GD"] for r in R)), per_person=pp(R),
                per_person_copiers=pp([r for r in R if r["copier"]]), per_person_others=pp([r for r in R if not r["copier"]]), n_copiers=sum(r["copier"] for r in R),
                raw_by_k={str(a): float(b) for a, b in zip(KG, tot)}, best_k_counts={b: best.count(b) for b in sorted(set(best))},
                per_person_by_dataset={w: pp([r for r in R if r["w"] == w]) for w in sorted({r["w"] for r in R})})
if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): KEYS = KEYS[:2] + KEYS[-2:]
    t0 = time.time(); print(f"D130 {PHASE}: {len(KEYS)} people x {len(KG)} k on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for i, r in enumerate(pool.imap_unordered(J, KEYS, chunksize=1)):
            R.append(r)
            if (i + 1) % 25 == 0: print(f"  {i + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    tag = "_smoke" if os.environ.get("SMOKE") else ""
    json.dump(R, open(f"{HERE}/results130_{PHASE}{tag}.json", "w"))
    A = analyze(R) if PHASE == "screen" else analyze(R, json.load(open(f"{HERE}/summary130_screen.json"))["k"])
    json.dump(A, open(f"{HERE}/summary130_{PHASE}{tag}.json", "w"), indent=1)
    print(f"\nDone in {time.time() - t0:.0f}s. BIC vs GD (negative = better; bar = -2/person = {-2*len(R)}):")
    print(f"  per-person jumpiness (6th knob): {A['per_person']:+.0f}  [copiers ({A['n_copiers']}): {A['per_person_copiers']:+.0f} | everyone else: {A['per_person_others']:+.0f}]")
    print(f"  one shared k={A['k']}: {A['shared']:+.0f} ({A['better']}/{len(R)} better)")
    print("  best k per person:", A["best_k_counts"]); print("  per-person by dataset:", {w: round(x) for w, x in A["per_person_by_dataset"].items()})
