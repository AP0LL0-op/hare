"""D132 (exploratory): knob-merge test. With jumpiness k added (D130), can one existing knob become a shared constant without loss?
For each person, store the best log-likelihood (maximized over the base rate a) for every combination of k x c x lapse x theta x f.
Then compare (BIC, n_params x ln n):  GD (k = 1, 5 knobs) | GD+k (6) | GD+k with ONE of {lapse, theta, f, c} fixed at a shared value (5).
The shared value is the one that minimizes the total over people (one global number). k grid widened (D130 had 71/386 at the top edge).
Usage: OMP_NUM_THREADS=1 python run132.py screen [procs]   -> Wall A + Simoens A + R110 dev screen (386)
       OMP_NUM_THREADS=1 python run132.py confirm [procs]  -> other 1,116 dev people (shared values fixed from the screen)
       python run132.py analyze screen|confirm"""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/d132"; sys.path.insert(0, f"{B}/d130")
PH = sys.argv[1] if len(sys.argv) > 1 else "screen"; WHICH = sys.argv[2] if PH == "analyze" else PH
sys.argv = ["x", WHICH]; exec(open(f"{B}/d130/run130.py").read().split("def copier")[0])
HERE = f"{B}/d132"                                   # (the exec above set HERE to d130)
KM = (.25, .33, .45, .6, .8, 1.0, 1.3, 1.7, 2.5, 3.5)
def J(key):
    p = PEOPLE[key]; T = np.full((len(KM), len(H.CG), len(H.LP), len(H.TP), len(H.F0)), -np.inf, np.float64)
    for i, k in enumerate(KM):
        for a in H.A:
            sh, qt, r = learn_k(p, a, k); at = H.G.rate(a, qt, r, "GD")
            for j, c in enumerate(H.CG):
                L = H.lik_hare(p, sh, qt, r, at, c)
                for l, lp in enumerate(H.LP): T[i, j, l] = np.maximum(T[i, j, l], L[lp].sum(-1))
    return key, len(p["y"]), T.astype(np.float32)
def analyze(which, shared=None):
    Z = np.load(f"{HERE}/tensor132_{which}.npz", allow_pickle=True); T = Z["T"].astype(np.float64); n = Z["n"]; w = Z["w"]; ln = np.log(n)
    i1 = KM.index(1.0); dims = dict(c=2, lapse=3, theta=4, f=5)
    def best(X, axes): return X.max(axis=tuple(axes)) if axes else X
    gd = -2*T[:, i1].reshape(len(n), -1).max(1) + 5*ln
    full = -2*T.reshape(len(n), -1).max(1) + 6*ln
    out = dict(n=len(n), GD=float(gd.sum()), GDk=float(full.sum()), GDk_minus_GD=float((full - gd).sum()), fixed={})
    for name, ax in dims.items():
        Xa = np.moveaxis(T, ax, 1)                                     # [person, value, ...]
        per_val = Xa.reshape(len(n), Xa.shape[1], -1).max(2)          # best ll per person for each fixed value
        bic_v = -2*per_val + 5*ln[:, None]
        j = int(np.argmin(bic_v.sum(0))) if shared is None else shared[name]
        vals = {"c": H.CG, "lapse": H.LP, "theta": H.TP, "f": H.F0}[name]
        out["fixed"][name] = dict(value=float(vals[j]), index=j, total=float(bic_v[:, j].sum()), vs_GDk=float(bic_v[:, j].sum() - full.sum()),
                                  vs_GD=float(bic_v[:, j].sum() - gd.sum()), better_than_GD=int((bic_v[:, j] < gd).sum()))
    out["by_dataset_GDk_minus_GD"] = {d: float((full - gd)[w == d].sum()) for d in sorted(set(w))}
    return out
if __name__ == "__main__":
    if PH == "analyze":
        sh = None
        if WHICH == "confirm": s = json.load(open(f"{HERE}/summary132_screen.json")); sh = {k: v["index"] for k, v in s["fixed"].items()}
        A = analyze(WHICH, sh); json.dump(A, open(f"{HERE}/summary132_{WHICH}.json", "w"), indent=1)
        print(f"{WHICH}: n={A['n']}  (BIC differences, negative = better; bar -2/person = {-2*A['n']})")
        print(f"  GD + jumpiness (6 knobs) vs GD (5): {A['GDk_minus_GD']:+.0f}")
        for k_, v in A["fixed"].items(): print(f"  jumpiness + {k_:5s} fixed at {v['value']:<5} (5 knobs): vs GD {v['vs_GD']:+8.0f} ({v['better_than_GD']}/{A['n']} better) | vs 6-knob {v['vs_GDk']:+8.0f}")
        print("  6-knob vs GD by dataset:", {d: round(x) for d, x in A["by_dataset_GDk_minus_GD"].items()}); sys.exit()
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    if os.environ.get("SMOKE"): KEYS = KEYS[:2] + KEYS[-2:]
    t0 = time.time(); print(f"D132 {PH}: {len(KEYS)} people x {len(KM)} k on {n} processes ...", flush=True); out = []
    with Pool(n) as pool:
        for i, r in enumerate(pool.imap_unordered(J, KEYS, chunksize=1)):
            out.append(r)
            if (i + 1) % 25 == 0: print(f"  {i + 1}/{len(KEYS)}, {time.time() - t0:.0f}s", flush=True)
    tag = "_smoke" if os.environ.get("SMOKE") else ""
    np.savez_compressed(f"{HERE}/tensor132_{PH}{tag}.npz", T=np.stack([r[2] for r in out]), n=np.array([r[1] for r in out]),
                        w=np.array([r[0][0] for r in out]), ids=np.array([r[0][1] for r in out]))
    print(f"done in {time.time() - t0:.0f}s; now: python run132.py analyze {PH}{tag}", flush=True)
