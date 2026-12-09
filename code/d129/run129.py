"""D129 (exploratory): a copy option. HARE's exact jump (move = the error, spread f*s) can also happen without surprise:
  P(jump) = pc + (1 - pc) * q * r      (pc = surprise-independent copy probability; GD's graded rate still uses q*r only)
pc is one shared number (grid), chosen on the screen; per-person pc (6th knob, penalty ln n) is scored from the same fits.
Motivation: D128, 11 'outcome copiers' (0.8% of dev people, 18% of Nassar 2019) copy the last outcome from trial one; N21 fits them via its
always-available total-update component. Harmonized scoring.
Usage: OMP_NUM_THREADS=1 python run129.py screen [procs]   -> Wall A + Simoens A + R110 dev screen (386)
       OMP_NUM_THREADS=1 python run129.py confirm [procs]  -> other 1,116 dev people; shared pc fixed from the screen."""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/d129"
for d in ("r122", "r116", "r115", "r110", "r105", "r99", "r84"): sys.path.insert(0, f"{B}/{d}")
import harm115 as H, data84 as D, seal105 as S, wall116 as WL, simoens122 as SM
PG = (.005, .01, .02, .05, .1, .2, .35, .5, .7)
PHASE = sys.argv[1] if len(sys.argv) > 1 else "screen"
P = D.load_all(); PEOPLE = {(w, p["id"]): p for w in D.SETS for p in P[w]}
for h in "AB":
    for p in S.load(h): PEOPLE[(p["w"], p["id"])] = p
for p in WL.load("A"): PEOPLE[("wallA", p["id"])] = p
for p in SM.load("A"): PEOPLE[(p["w"], p["id"])] = p
DEVSCREEN = [tuple(x) for x in json.load(open(f"{B}/r110/sample110.json"))["screen"]]
OPEN = [k for k in PEOPLE if k[0] in ("wallA", "sim1A", "sim2A")]
KEYS = OPEN + DEVSCREEN if PHASE == "screen" else sorted(set(PEOPLE) - set(DEVSCREEN) - set(OPEN))
def J(key):
    p = PEOPLE[key]; out = dict(w=key[0], id=key[1], n=len(p["y"]), GD=H.fit_gd(p)["bic"], CP=[])
    for pc in PG:
        def gen():
            for a in H.A:
                sh, qt, r = H.M.learn(p, a); at = H.G.rate(a, qt, r, "GD")
                Dfix = pc + (1 - pc)*qt*r                                # jump probability with the copy option
                for c in H.CG:
                    d, y = p["d"], p["y"]; w = H.Cm.wr_(p); z0 = p["z0"]; T_ = H.TP[:, None, None]; Ph = 0.; Pm = 0.
                    fu = H.npdf(w(y - d)[None, :], 0., H.F0[:, None]*sh[None, :])
                    for x, g in zip(H.GX, H.GW):
                        dk = d[None, :] + x*H.F0[:, None]*sh[None, :]; uk = at[None, :]*dk; hk = (np.abs(uk)[None]/sh < T_).astype(float)
                        Ph = Ph + g*hk; Pm = Pm + g*(1 - hk)*H.npdf(w(y[None, :] - uk), 0., np.sqrt((c*uk)**2 + z0**2))[None]
                    yield dict(a=float(a), c=c), H._combine(y, Dfix, fu, Ph, Pm)
        out["CP"].append(H._best(p, gen(), 5)["bic"])
    return out
def analyze(R, shared=None):
    tot = np.array([sum(r["CP"][j] - r["GD"] for r in R) for j in range(len(PG))])
    if shared is None: j = int(np.argmin(tot)); dsh = float(tot[j] + np.log(sum(r["n"] for r in R)))
    else: j = PG.index(shared); dsh = float(tot[j])
    per = float(sum(min([r["GD"]] + r["CP"]) + np.log(r["n"]) - r["GD"] for r in R))
    return dict(n=len(R), pc=PG[j], shared=dsh, better=int(sum(r["CP"][j] < r["GD"] for r in R)), per_person=per, raw_by_pc={str(a): float(b) for a, b in zip(PG, tot)},
                by_dataset={w: float(sum(r["CP"][j] - r["GD"] for r in R if r["w"] == w)) for w in sorted({r["w"] for r in R})},
                per_person_by_dataset={w: float(sum(min([r["GD"]] + r["CP"]) + np.log(r["n"]) - r["GD"] for r in R if r["w"] == w)) for w in sorted({r["w"] for r in R})})
if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): KEYS = KEYS[:2] + KEYS[-2:]
    t0 = time.time(); print(f"D129 {PHASE}: {len(KEYS)} people x {len(PG)} pc on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for i, r in enumerate(pool.imap_unordered(J, KEYS, chunksize=1)):
            R.append(r)
            if (i + 1) % 25 == 0: print(f"  {i + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    tag = "_smoke" if os.environ.get("SMOKE") else ""
    json.dump(R, open(f"{HERE}/results129_{PHASE}{tag}.json", "w"))
    A = analyze(R) if PHASE == "screen" else analyze(R, json.load(open(f"{HERE}/summary129_screen.json"))["pc"])
    json.dump(A, open(f"{HERE}/summary129_{PHASE}{tag}.json", "w"), indent=1)
    print(f"\nDone in {time.time() - t0:.0f}s. BIC vs GD (negative = better; bar = -2/person = {-2*len(R)}):")
    print(f"  shared pc={A['pc']}: {A['shared']:+.0f} ({A['better']}/{len(R)} better)   per-person pc (6th knob): {A['per_person']:+.0f}")
    print("  shared, by dataset:", {w: round(x) for w, x in A["by_dataset"].items()})
    print("  per-person, by dataset:", {w: round(x) for w, x in A["per_person_by_dataset"].items()})
