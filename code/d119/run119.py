"""D119 (exploratory): is HARE's update-noise floor z0 worth fitting? GD (graded HARE) with harmonized scoring (R115); only z0 varies.
z0 = minimum scatter of an ordinary move (response/motor precision), currently fixed per dataset by convention. Since R115 it no longer scores zeros.
Grid: z0 = m * (dataset convention), m in M below. Every person is fitted at every grid value (all 5 GD knobs refit each time).
  B (shared): one m per dataset, chosen on the screen; penalty ln(total trials in that dataset's screen people) per dataset.
  C (per person): each person's best m; penalty ln(n_trials) per person (a 6th knob).
Usage: OMP_NUM_THREADS=1 python run119.py screen [procs]   -> Wall A (51) + R110 20% dev screen (284)
       OMP_NUM_THREADS=1 python run119.py confirm [procs]  -> other 1,116 dev people. B is tested OUT OF SAMPLE there (m fixed from the screen, no penalty);
                                                           C is refit per person as on the screen. No re-selection."""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/d119"
for d in ("r116", "r115", "r110", "r105", "r99", "r84"): sys.path.insert(0, f"{B}/{d}")
import harm115 as H, data84 as D, seal105 as S, wall116 as WL
M = (0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0)
PHASE = sys.argv[1] if len(sys.argv) > 1 else "screen"
P = D.load_all(); PEOPLE = {(w, p["id"]): p for w in D.SETS for p in P[w]}
for h in "AB":
    for p in S.load(h): PEOPLE[(p["w"], p["id"])] = p
for p in WL.load("A"): PEOPLE[("wallA", p["id"])] = p
DEVSCREEN = [tuple(x) for x in json.load(open(f"{B}/r110/sample110.json"))["screen"]]
WALL = [k for k in PEOPLE if k[0] == "wallA"]
KEYS = WALL + DEVSCREEN if PHASE == "screen" else sorted(set(PEOPLE) - set(DEVSCREEN) - set(WALL))
def J(k):
    p = PEOPLE[k]; z = float(np.atleast_1d(p["z0"])[0]); out = dict(w=k[0], id=k[1], n=len(p["y"]), z0=z, bic=[])
    for m in M:
        q = dict(p); q["z0"] = z*m; out["bic"].append(H.fit_gd(q)["bic"])
    return out
def analyze(R, shared=None):
    i1 = M.index(1.0); base = sum(r["bic"][i1] for r in R)
    C = sum(min(r["bic"]) + np.log(r["n"]) for r in R) - base
    perm = {}; Bsum = 0.; ch = {}
    for w in sorted(set(r["w"] for r in R)):
        Rw = [r for r in R if r["w"] == w]; tot = np.sum([r["bic"] for r in Rw], axis=0); bw = sum(r["bic"][i1] for r in Rw)
        if shared is None:
            j = int(np.argmin(tot)); ch[w] = M[j]; dB = tot[j] + np.log(sum(r["n"] for r in Rw)) - bw
        else:
            j = M.index(shared.get(w, 1.0)); dB = tot[j] - bw
        perm[w] = dict(n=len(Rw), best_m=M[int(np.argmin(tot))], used_m=M[j], dB=float(dB),
                       dC=float(sum(min(r["bic"]) + np.log(r["n"]) - r["bic"][i1] for r in Rw)),
                       raw_by_m={str(m): float(t - bw) for m, t in zip(M, tot)})
        Bsum += dB
    pm = [M[int(np.argmin(r["bic"]))] for r in R]
    return dict(B_total=float(Bsum), C_total=float(C), chosen_m=ch or shared, per_dataset=perm,
                person_best_m_counts={str(m): pm.count(m) for m in M}, n=len(R))
if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): KEYS = KEYS[:2] + KEYS[-2:]
    t0 = time.time(); print(f"D119 {PHASE}: {len(KEYS)} people x {len(M)} z0 values on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for i, r in enumerate(pool.imap_unordered(J, KEYS, chunksize=1)):
            R.append(r)
            if (i + 1) % 25 == 0: print(f"  {i + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    tag = "_smoke" if os.environ.get("SMOKE") else ""
    json.dump(R, open(f"{HERE}/results119_{PHASE}{tag}.json", "w"))
    if PHASE == "screen": A = analyze(R)
    else: A = analyze(R, json.load(open(f"{HERE}/summary119_screen.json"))["chosen_m"])
    json.dump(A, open(f"{HERE}/summary119_{PHASE}{tag}.json", "w"), indent=1)
    print(f"\nDone in {time.time() - t0:.0f}s. BIC vs the fixed convention (negative = better):")
    print(f"  B shared z0 per dataset: {A['B_total']:+.0f}{'  (out of sample, m fixed from screen)' if PHASE == 'confirm' else ''}")
    print(f"  C z0 per person (6th knob): {A['C_total']:+.0f}")
    for w, s in A["per_dataset"].items(): print(f"   {w:9s} n={s['n']:4d} best m={s['best_m']:<5} used m={s['used_m']:<5} B {s['dB']:+8.0f}  C {s['dC']:+8.0f}")
    print("  per-person best m counts:", A["person_best_m_counts"])
