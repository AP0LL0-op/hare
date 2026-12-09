"""D123 (exploratory): settling counter. After a reset, HARE's ordinary rate starts high and settles toward the person's rate a as tries accumulate.
n_t = tries since the last reset, soft-reset by HARE's own reset probability D = q*r:  n_(t+1) = 1 + (1 - D_t) * n_t  (n_0 = 0).
Counter rate:  s_t = c / (n_t + c)   (c = prior count; c = 1 is the parameter-free version, like HARE's noise learner).
  SC (counter replaces the graded boost):  a_t = a + (1 - a) * s_t
  SU (counter + graded boost):             a_t = a + (1 - a) * [1 - (1 - s_t)(1 - D_t)]
c is one shared number (grid), chosen on the screen. Hold rule, reset branch, scoring (harmonized) unchanged; 5 per-person knobs.
Step-1 evidence (D123 notes): holds rise with tries since the last big surprise beyond what GD predicts (dev, Wall A, Simoens A).
Usage: OMP_NUM_THREADS=1 python run123.py screen [procs]   -> Wall A (51) + Simoens A (51) + R110 dev screen (284)
       OMP_NUM_THREADS=1 python run123.py confirm [procs]  -> other 1,116 dev: c fixed from the screen (out of sample)."""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/d123"
for d in ("r122", "r116", "r115", "r110", "r105", "r99", "r84"): sys.path.insert(0, f"{B}/{d}")
import harm115 as H, data84 as D, seal105 as S, wall116 as WL, simoens122 as SM
CG_ = (.5, 1., 2., 4.); VARS = ("SC", "SU")
PHASE = sys.argv[1] if len(sys.argv) > 1 else "screen"
P = D.load_all(); PEOPLE = {(w, p["id"]): p for w in D.SETS for p in P[w]}
for h in "AB":
    for p in S.load(h): PEOPLE[(p["w"], p["id"])] = p
for p in WL.load("A"): PEOPLE[("wallA", p["id"])] = p
for p in SM.load("A"): PEOPLE[(p["w"], p["id"])] = p
DEVSCREEN = [tuple(x) for x in json.load(open(f"{B}/r110/sample110.json"))["screen"]]
OPEN = [k for k in PEOPLE if k[0] in ("wallA", "sim1A", "sim2A")]
KEYS = OPEN + DEVSCREEN if PHASE == "screen" else sorted(set(PEOPLE) - set(DEVSCREEN) - set(OPEN))
def rate(p, a, qt, r, v, c):
    Dt = qt*r; n = np.zeros(len(r)); m = 0.   # the count runs across block breaks: HARE gets no block signal, only its own resets
    for t in range(len(r)):
        n[t] = m; m = 1 + (1 - Dt[t])*m
    s = c/(n + c)
    g = s if v == "SC" else 1 - (1 - s)*(1 - Dt)
    return np.minimum(a + (1 - a)*g, .999)
def J(key):
    p = PEOPLE[key]; out = dict(w=key[0], id=key[1], n=len(p["y"]), GD=H.fit_gd(p)["bic"])
    for v in VARS:
        res = []
        for c in CG_:
            def gen():
                for a in H.A:
                    sh, qt, r = H.M.learn(p, a); at = rate(p, a, qt, r, v, c)
                    for cc in H.CG: yield dict(a=float(a), c=cc), H.lik_hare(p, sh, qt, r, at, cc)
            res.append(H._best(p, gen(), 5)["bic"])
        out[v] = res
    return out
def analyze(R, shared=None):
    out = {"n": len(R)}
    for v in VARS:
        tot = np.array([sum(r[v][j] - r["GD"] for r in R) for j in range(len(CG_))])
        if shared is None: j = int(np.argmin(tot)); dsh = float(tot[j] + np.log(sum(r["n"] for r in R)))
        else: j = CG_.index(shared[v]); dsh = float(tot[j])
        out[v] = dict(c=CG_[j], shared=dsh, better=int(sum(r[v][j] < r["GD"] for r in R)), free_c1=float(tot[CG_.index(1.)]),
                      raw_by_c={str(c): float(t) for c, t in zip(CG_, tot)},
                      by_dataset={w: float(sum(r[v][j] - r["GD"] for r in R if r["w"] == w)) for w in sorted({r["w"] for r in R})})
    return out
if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): KEYS = KEYS[:2] + KEYS[-2:]
    t0 = time.time(); print(f"D123 {PHASE}: {len(KEYS)} people x 2 variants x {len(CG_)} c on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for i, r in enumerate(pool.imap_unordered(J, KEYS, chunksize=1)):
            R.append(r)
            if (i + 1) % 25 == 0: print(f"  {i + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    tag = "_smoke" if os.environ.get("SMOKE") else ""
    json.dump(R, open(f"{HERE}/results123_{PHASE}{tag}.json", "w"))
    A = analyze(R) if PHASE == "screen" else analyze(R, {v: s["c"] for v, s in json.load(open(f"{HERE}/summary123_screen.json")).items() if v in VARS})
    json.dump(A, open(f"{HERE}/summary123_{PHASE}{tag}.json", "w"), indent=1)
    print(f"\nDone in {time.time() - t0:.0f}s. BIC vs GD (negative = better; bar = -2/person = {-2*len(R)}):")
    for v in VARS:
        s = A[v]; print(f"  {v}: c={s['c']}: {s['shared']:+.0f} ({s['better']}/{len(R)} better); parameter-free c=1: {s['free_c1']:+.0f}")
        print("      by dataset:", {w: round(x) for w, x in s["by_dataset"].items()})
