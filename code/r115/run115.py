"""R115 runner: refit all models with harmonized (discrete-zero) scoring.
python3 run115.py dev [processes]     -> 1,400 development people
python3 run115.py sealed [processes]  -> McGuire 2014 + Vaghi 2017 (already opened in R111; exploratory re-scoring only)"""
import sys, os, json, time
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r115"
for d in ("r115", "r105", "r84"): sys.path.insert(0, f"{B}/{d}")
import harm115 as H
PHASE = sys.argv[1] if len(sys.argv) > 1 else "dev"
if PHASE == "dev":
    import data84 as D, seal105 as S
    P = D.load_all(); PEOPLE = [p for w in D.SETS for p in P[w]]
    for h in "AB": PEOPLE += S.load(h)
else:
    sys.path.insert(0, "/home/apollo/biological computing/r111run/bc/r111"); import fresh111 as FR
    PEOPLE = FR.load_mcguire() + FR.load_vaghi()
def J(i):
    p = PEOPLE[i]; o = dict(w=p["w"], id=p["id"], group=p.get("group"), n_zero=int((p["y"] == 0).sum()), n=len(p["y"]))
    for m, f in H.MODELS.items(): o[m] = f(p) if m != "N21" else H.fit_n21(p, seed=i)
    return o
if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2); idx = list(range(len(PEOPLE)))
    if os.environ.get("SMOKE"): idx = idx[:2] + idx[-2:]
    t0 = time.time(); print(f"R115 {PHASE}: {len(idx)} people x {len(H.MODELS)} models on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for j, r in enumerate(pool.imap_unordered(J, idx, chunksize=2)):
            R.append(r)
            if (j + 1) % 100 == 0: print(f"  {j + 1}/{len(idx)}, {time.time() - t0:.0f}s", flush=True)
    tag = PHASE + ("_smoke" if os.environ.get("SMOKE") else "")
    json.dump(R, open(f"{HERE}/results115_{tag}.json", "w")); print(f"done in {time.time() - t0:.0f}s -> results115_{tag}.json; now: python3 analyze115.py {PHASE}", flush=True)
