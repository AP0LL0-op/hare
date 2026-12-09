"""D121 (exploratory): an engagement state on HARE's hold threshold (from D120: holding rises over the session, comes in streaks, and drops
after big surprises; lapse itself is just pi). Base: GD, harmonized scoring. Hold test becomes |u|/s < theta * g_t, with g_t >= 0:
  ST (sticky):     g = 1 + k * [previous move was an exact zero]                 (the person's own last response; adjacent trials only)
  DR (drift):      g = 1 + k * log(1 + t/100)                                     (t = trials so far in the session)
  RE (re-engage):  g = 1 - k * r_(t-1)                                            (big surprise on the last trial lowers the threshold)
  EN (engagement): e_t = (1 - .1) e_(t-1) + .1 * [zero at t-1];  e_t *= (1 - r_(t-1));  g = 1 + k * e_t   (sticky + drift + re-engage in one leaky state)
k is one new number. Scored two ways: per person (6th knob, penalty ln n) and one shared k for everyone (chosen on the screen).
Usage: OMP_NUM_THREADS=1 python run121.py screen [procs]   -> Wall A (51) + R110 dev screen (284)
       OMP_NUM_THREADS=1 python run121.py confirm [procs]  -> other 1,116 dev: shared k fixed from the screen (out of sample) + per-person refit."""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/d121"
for d in ("r116", "r115", "r110", "r105", "r99", "r84"): sys.path.insert(0, f"{B}/{d}")
import harm115 as H, data84 as D, seal105 as S, wall116 as WL
GRID = {"ST": (.25, .5, 1., 2., 4.), "DR": (.1, .25, .5, 1., 2.), "RE": (.25, .5, .75, .9, 1.), "EN": (.5, 1., 2., 4., 8.)}
PHASE = sys.argv[1] if len(sys.argv) > 1 else "screen"
P = D.load_all(); PEOPLE = {(w, p["id"]): p for w in D.SETS for p in P[w]}
for h in "AB":
    for p in S.load(h): PEOPLE[(p["w"], p["id"])] = p
for p in WL.load("A"): PEOPLE[("wallA", p["id"])] = p
DEVSCREEN = [tuple(x) for x in json.load(open(f"{B}/r110/sample110.json"))["screen"]]
WALL = [k for k in PEOPLE if k[0] == "wallA"]
KEYS = WALL + DEVSCREEN if PHASE == "screen" else sorted(set(PEOPLE) - set(DEVSCREEN) - set(WALL))
def lik(p, sh, qt, r, at, c, g):
    d, y = p["d"], p["y"]; w = H.Cm.wr_(p); D_ = qt*r; z0 = p["z0"]; T_ = H.TP[:, None, None]; Ph = 0.; Pm = 0.; sg = sh*g
    fu = H.npdf(w(y - d)[None, :], 0., H.F0[:, None]*sh[None, :])
    for x, gw in zip(H.GX, H.GW):
        dk = d[None, :] + x*H.F0[:, None]*sh[None, :]; uk = at[None, :]*dk; hk = (np.abs(uk)[None]/np.maximum(sg, 1e-12) < T_).astype(float)
        Ph = Ph + gw*hk; Pm = Pm + gw*(1 - hk)*H.npdf(w(y[None, :] - uk), 0., np.sqrt((c*uk)**2 + z0**2))[None]
    return H._combine(y, D_, fu, Ph, Pm)
def gvec(p, r, v, k):
    n = len(r); z = (p["y"] == 0).astype(float); adj = np.r_[False, np.asarray(p["hasnext"][:-1], bool)]
    zp = np.where(adj, np.r_[0., z[:-1]], 0.); rp = np.where(adj, np.r_[0., r[:-1]], 0.)
    if v == "ST": return 1 + k*zp
    if v == "DR": return 1 + k*np.log1p(np.arange(n)/100)
    if v == "RE": return np.maximum(1 - k*rp, 0.)
    e = np.zeros(n); s = 0.
    for t in range(n):
        if adj[t]: s = (.9*s + .1*zp[t])*(1 - rp[t])
        e[t] = s
    return 1 + k*e
def J(key):
    p = PEOPLE[key]; n = len(p["y"]); out = dict(w=key[0], id=key[1], n=n, GD=H.fit_gd(p)["bic"])
    for v, ks in GRID.items():
        res = []
        for k in ks:
            def gen():
                for a in H.A:
                    sh, qt, r = H.M.learn(p, a); at = H.G.rate(a, qt, r, "GD"); g = gvec(p, r, v, k)
                    for c in H.CG: yield dict(a=float(a), c=c), lik(p, sh, qt, r, at, c, g)
            res.append(H._best(p, gen(), 5)["bic"])
        out[v] = res
    return out
def analyze(R, shared=None):
    out = {"n": len(R)}
    for v, ks in GRID.items():
        per = sum(min([r["GD"]] + r[v]) + np.log(r["n"]) - r["GD"] for r in R)
        tot = np.array([sum(r[v][j] - r["GD"] for r in R) for j in range(len(ks))])
        if shared is None: j = int(np.argmin(tot)); sh_d = float(tot[j] + np.log(sum(r["n"] for r in R))); kk = ks[j]
        else: kk = shared[v]; j = ks.index(kk); sh_d = float(tot[j])
        byw = {w: float(sum(r[v][j] - r["GD"] for r in R if r["w"] == w)) for w in sorted(set(r["w"] for r in R))}
        better = int(sum(r[v][j] < r["GD"] for r in R))
        out[v] = dict(per_person=float(per), shared_k=kk, shared=sh_d, shared_better=better, raw_by_k={str(a): float(b) for a, b in zip(ks, tot)}, by_dataset_shared=byw)
    return out
if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): KEYS = KEYS[:2] + KEYS[-2:]
    t0 = time.time(); print(f"D121 {PHASE}: {len(KEYS)} people x 4 variants x 5 k on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for i, r in enumerate(pool.imap_unordered(J, KEYS, chunksize=1)):
            R.append(r)
            if (i + 1) % 25 == 0: print(f"  {i + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    tag = "_smoke" if os.environ.get("SMOKE") else ""
    json.dump(R, open(f"{HERE}/results121_{PHASE}{tag}.json", "w"))
    A = analyze(R) if PHASE == "screen" else analyze(R, {v: s["shared_k"] for v, s in json.load(open(f"{HERE}/summary121_screen.json")).items() if v in GRID})
    json.dump(A, open(f"{HERE}/summary121_{PHASE}{tag}.json", "w"), indent=1)
    print(f"\nDone in {time.time() - t0:.0f}s. BIC vs GD (negative = better; bar = -2 per person = {-2*len(R)}):")
    for v in GRID:
        s = A[v]; print(f"  {v}: shared k={s['shared_k']}: {s['shared']:+.0f} ({s['shared_better']}/{len(R)} better)   per-person k: {s['per_person']:+.0f}")
        print("      shared by dataset:", {w: round(x) for w, x in s["by_dataset_shared"].items()})
