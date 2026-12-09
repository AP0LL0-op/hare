"""R133: sealed test of HARE-6 (GD + jumpiness k) on Foucault & Meyniel 2024, magnitude task (harmonized scoring, noise-blind for all models).
python3 run133.py A [processes]  -> split A pipeline check (open split)
python3 run133.py B [processes]  -> sealed split B, ONCE (verifies FROZEN133.txt + B hashes; refuses a second run). Split C is refused here."""
import sys, os, json, time, hashlib, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r133"
SPLIT = sys.argv[1] if len(sys.argv) > 1 else "A"
if SPLIT not in ("A", "B"): sys.exit("R133 runs on split A or B only (C is the reserve for the next major version).")
if SPLIT == "B":
    for line in open(f"{HERE}/FROZEN133.txt"):
        if line.strip() and not line.startswith("#"):
            h, f = line.split(None, 1); f = f.strip()
            if hashlib.sha256(open(f"{B}/{f}", "rb").read()).hexdigest() != h: sys.exit(f"FROZEN code changed: {f} - abort")
    print("frozen code verified", flush=True)
sys.path.insert(0, HERE); sys.path.insert(0, f"{B}/fm24")
import hare6_133 as M, fm24_133 as L
H = M.H; PEOPLE = L.load(SPLIT)
if os.environ.get("SMOKE"): PEOPLE = PEOPLE[:2]
def J(i):
    p = PEOPLE[i]; o = dict(w=p["w"], id=p["id"], study=p["study"], n=len(p["y"]), n_zero=int((p["y"] == 0).sum()), copier=M.copier(p))
    gd = H.fit_gd(p); o["GD"] = gd; o["H6"] = M.fit_hare6(p, gd); o["H6SU"] = M.fit_hare6(p, su=True)
    o["MISH"] = H.fit_mish(p); o["RBOSB"] = M.fit_rbos_blind(p); o["N21B"] = M.fit_n21_blind(p, seed=i)
    o["obs"] = list(M.behav(p["d"], p["y"])); o["h"] = H.W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist()
    kh = dict(o["H6"]["knobs"]); sg, pg = M.sim(p, dict(gd, k=1.), np.random.default_rng(13300 + i)); s6, p6 = M.sim(p, kh, np.random.default_rng(13300 + i))
    o.update(beh_GD=sg.tolist(), beh_H6=s6.tolist(), sim_GD=pg.tolist(), sim_H6=p6.tolist()); return o
if __name__ == "__main__":
    tag = "_smoke" if os.environ.get("SMOKE") else ""; out = f"{HERE}/results133_{SPLIT}{tag}.json"
    if SPLIT == "B" and os.path.exists(out): sys.exit("results133_B.json exists: split B has already been opened once. Not re-running.")
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    t0 = time.time(); print(f"R133 split {SPLIT}: {len(PEOPLE)} people on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for j, r in enumerate(pool.imap_unordered(J, range(len(PEOPLE)), chunksize=1)):
            R.append(r); print(f"  {j + 1}/{len(PEOPLE)}, {time.time() - t0:.0f}s", flush=True)
    json.dump(dict(R=R, opened=time.strftime("%Y-%m-%d %H:%M:%S")), open(out, "w"), default=float)
    print(f"done in {time.time() - t0:.0f}s -> {out}; now: python3 analyze133.py {SPLIT}", flush=True)
