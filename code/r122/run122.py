"""R122: sealed test of GD + engagement state (EN) on fresh data (Simoens et al., OSF be4td), harmonized scoring.
python3 run122.py A [processes]  -> half A pipeline check (exploration half)
python3 run122.py B [processes]  -> sealed half B, ONCE (verifies FROZEN.txt and the half-B hashes; refuses a second run)"""
import sys, os, json, time, hashlib, numpy as np
from multiprocessing import Pool
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r122"
HALF = sys.argv[1] if len(sys.argv) > 1 else "A"
if HALF == "B":
    for line in open(f"{HERE}/FROZEN.txt"):
        if line.strip() and not line.startswith("#"):
            h, f = line.split(None, 1); f = f.strip()
            if hashlib.sha256(open(f"{B}/{f}", "rb").read()).hexdigest() != h: sys.exit(f"FROZEN code changed: {f} - abort")
    print("frozen code verified", flush=True)
sys.path.insert(0, HERE)
import en122 as E, simoens122 as S
H = E.H; PEOPLE = S.load(HALF)
def J(i):
    p = PEOPLE[i]; o = dict(w=p["w"], id=p["id"], n=len(p["y"]), n_zero=int((p["y"] == 0).sum()))
    fg = H.fit_gd(p); fe = E.fit_en(p); o["GD"] = fg; o["EN"] = fe
    o["MISH"] = H.fit_mish(p); o["RBOS"] = H.fit_rbos(p); o["N21"] = H.fit_n21(p, seed=i)
    adj = E._adj(p); o["obs"] = list(map(float, E.behav(p["d"], p["y"], adj))); o["h"] = H.W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist()
    sg, pg = E.sim(p, fg, False, np.random.default_rng(12200 + i)); se, pe = E.sim(p, fe, True, np.random.default_rng(12200 + i))
    o.update(beh_GD=sg.tolist(), beh_EN=se.tolist(), sim_GD=pg.tolist(), sim_EN=pe.tolist()); return o
if __name__ == "__main__":
    out = f"{HERE}/results122_{HALF}.json"
    if HALF == "B" and os.path.exists(out): sys.exit("results122_B.json exists: half B has already been opened once. Not re-running.")
    n = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    t0 = time.time(); print(f"R122 half {HALF}: {len(PEOPLE)} people on {n} processes ...", flush=True); R = []
    with Pool(n) as pool:
        for j, r in enumerate(pool.imap_unordered(J, range(len(PEOPLE)), chunksize=1)):
            R.append(r)
            if (j + 1) % 10 == 0: print(f"  {j + 1}/{len(PEOPLE)}, {time.time() - t0:.0f}s", flush=True)
    json.dump(dict(R=R, opened=time.strftime("%Y-%m-%d %H:%M:%S")), open(out, "w"), default=float)
    print(f"done in {time.time() - t0:.0f}s -> {out}; now: python3 analyze122.py {HALF}", flush=True)
