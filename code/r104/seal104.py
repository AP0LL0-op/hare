"""R104: one script for the half-A pipeline check and the single half-B opening. Usage: python3 -I seal104.py A|B"""
import sys, os, json, glob, hashlib, time, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/bc/r104"); sys.path.insert(0, "/home/claude/bc/r99"); sys.path.insert(0, "/home/claude/bc/r84"); sys.path.insert(0, "/home/claude/bc/d93")
import data84 as D, swap99 as MS, swap93 as M93, rbo104 as RB, rbos104 as RS
sys.path.insert(0, "/home/claude/bc/r62"); import noiseN as NN
W = D.W; BASE = "/home/claude/fou2_untrusted/repo/data/random-walk-env"; LEDGER = json.load(open("/home/claude/r76_untrusted/r76/LEDGER.json"))
def wrap(z): return (np.asarray(z, float) + 180.) % 360. - 180.
def load(half):
    ids = LEDGER["half_A"] if half == "A" else sorted(LEDGER["half_B_sealed"])
    if half == "B":
        for k, want in LEDGER["half_B_sealed"].items():
            h = hashlib.sha256()
            for f in sorted(glob.glob(f"{BASE}/{k}/*")): h.update(open(f, "rb").read())
            if h.hexdigest() != want: sys.exit(f"HASH MISMATCH {k} — abort")
        print("half B: all 15 hashes verified", flush=True)
    P = []
    for sd in ids:
        sid = sd[4:]; seq = []
        files = sorted(glob.glob(f"{BASE}/{sd}/infer-bet_version-rw_sub-{sid}_block-*.json"), key=lambda f: int(f.split("_block-")[1][:-5]))
        for f in files:
            B = json.load(open(f)); o = np.array(B["obs"], float); b = np.array(B["betloc"], float); s = np.array(B["hsd"], float)
            if len(o) < 10: continue
            seq.append(dict(ctx="CP", d=wrap(o[:-1] - b[:-1]), y=wrap(b[1:] - b[:-1]), sig=s[:-1], H=.0625))
        x = dict(id=sid, seq=seq, U=1/360., z0=1., rng=360.); p = W.add_dists(x, W.F6.flatten_b(x, True), True); p["w"] = "fou2" + half; P.append(p)
    return P
def J(p):
    t = time.time(); o = dict(id=p["id"], h=W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    o["MiShL"] = MS.fit(p); o["M1Sh"] = M93.fit(p, "U"); o["M1N"] = NN.fit(p); o["RBO"] = RB.fit(p); o["RBOS"] = RS.fit(p)
    rng = np.random.default_rng(10404); o["own_MiShL"] = MS.sim(p, o["MiShL"], rng).tolist()
    rng = np.random.default_rng(10404); o["own_M1Sh"] = M93.sim(p, o["M1Sh"], "U", rng).tolist()
    o["sec"] = time.time() - t; return o
def g(rs, key): return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:12])*100)
if __name__ == "__main__":
    half = sys.argv[1]; P = load(half); print(f"half {half}: {len(P)} people, {np.median([len(p['y']) for p in P]):.0f} trials each", flush=True)
    with Pool(2) as pool: R = pool.map(J, P)
    n = len(R); bar = 2*n; out = dict(half=half, n=n)
    tot = lambda m: float(sum(r[m]["bic"] for r in R))
    out["dBIC_MiShL_vs"] = {m: tot("MiShL") - tot(m) for m in ("M1Sh", "M1N", "RBO", "RBOS")}
    out["n_better_than_M1Sh"] = int(sum(r["MiShL"]["bic"] < r["M1Sh"]["bic"] for r in R))
    out["per_person_dBIC_vs_M1Sh"] = {r["id"]: float(r["MiShL"]["bic"] - r["M1Sh"]["bic"]) for r in R}
    out["beh"] = dict(MiShL=g(R, "own_MiShL"), M1Sh=g(R, "own_M1Sh")); rng = np.random.default_rng(104); bs = []
    for _ in range(2000):
        i = rng.integers(0, n, n); B = [R[j] for j in i]; bs.append(g(B, "own_MiShL") - g(B, "own_M1Sh"))
    out["beh_ci"] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    P1 = out["dBIC_MiShL_vs"]["M1Sh"] < -bar and out["n_better_than_M1Sh"] >= 8; P2 = all(v <= -bar for k, v in out["dBIC_MiShL_vs"].items() if k != "M1Sh")
    P3 = out["beh_ci"][0] <= 0; out["P"] = dict(P1=P1, P2=P2, P3=P3); out["verdict"] = "CONFIRMED" if (P1 and P3) else "NOT CONFIRMED"
    out["c_median"] = float(np.median([r["MiShL"]["c"] for r in R])); out["sec_per_person"] = float(np.median([r["sec"] for r in R]))
    json.dump(dict(summary=out, R=R), open(f"/home/claude/bc/r104/seal104_{half}.json", "w"))
    print(json.dumps(out, indent=1))
