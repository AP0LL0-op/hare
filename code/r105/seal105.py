"""R105: Mish vs M1S-h / M1N / textbook RBO / fair RBO-S on Seow & Gillan 2020 (Vaghi-design predictive-inference task, 0-360 deg, noise SD 12).
Usage: python3 seal105.py A|B [processes]. A = exploration half (pipeline check). B = sealed half: file hash verified against the ledger before parsing."""
import sys, os, json, hashlib, time, csv, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r105"
for d in ("r104", "r99", "r84", "d93", "r62"): sys.path.insert(0, f"/home/claude/bc/{d}")
import data84 as D, swap99 as MS, swap93 as M93, rbo104 as RB, rbos104 as RS, noiseN as NN
W = D.W; L = json.load(open(os.path.join(HERE, "LEDGER_seow.json")))
def wrap(z): return (np.asarray(z, float) + 180.) % 360. - 180.
def load(half):
    f = os.path.join(HERE, "halfA.csv" if half == "A" else "halfB_sealed.csv")
    if half == "B":
        if hashlib.sha256(open(f, "rb").read()).hexdigest() != L["half_B_file_sha256"]: sys.exit("HASH MISMATCH — abort")
        print("half B file hash verified against the ledger", flush=True)
    rows = list(csv.DictReader(open(f))); by = {}
    for r in rows: by.setdefault(r["id"], []).append(r)
    P = []
    for sid in sorted(by):
        R = sorted(by[sid], key=lambda r: int(r["nTrial"])); seq = []
        for blk in sorted({int(r["nBlock"]) for r in R}):
            B = [r for r in R if int(r["nBlock"]) == blk]
            if len(B) < 10: continue
            o = np.array([float(r["refLoc"]) for r in B]); b = np.array([float(r["buckPosR"]) for r in B])
            seq.append(dict(ctx="CP", d=wrap(o[:-1] - b[:-1]), y=wrap(b[1:] - b[:-1]), sig=np.full(len(o) - 1, 12.), H=float(B[0]["hazRate"])))
        x = dict(id=sid, seq=seq, U=1/360., z0=1., rng=360.); p = W.add_dists(x, W.F6.flatten_b(x, True), True); p["w"] = "seow" + half; P.append(p)
    return P
def J(p):
    o = dict(id=p["id"], h=W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    o["MiShL"] = MS.fit(p); o["M1Sh"] = M93.fit(p, "U"); o["M1N"] = NN.fit(p); o["RBO"] = RB.fit(p); o["RBOS"] = RS.fit(p)
    rng = np.random.default_rng(10505); o["own_MiShL"] = MS.sim(p, o["MiShL"], rng).tolist()
    rng = np.random.default_rng(10505); o["own_M1Sh"] = M93.sim(p, o["M1Sh"], "U", rng).tolist()
    return o
def g(rs, key): return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:12])*100)
if __name__ == "__main__":
    half = sys.argv[1]; n_proc = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 2)
    P = load(half); t0 = time.time(); print(f"R105 half {half}: {len(P)} people on {n_proc} processes ...", flush=True)
    if os.environ.get("SMOKE"): P = P[:2]
    with Pool(n_proc) as pool: R = pool.map(J, P, chunksize=2)
    n = len(R); bar = 2*n; tot = lambda m: float(sum(r[m]["bic"] for r in R)); out = dict(half=half, n=n)
    out["dBIC_MiShL_vs"] = {m: tot("MiShL") - tot(m) for m in ("M1Sh", "M1N", "RBO", "RBOS")}
    out["n_better_than_M1Sh"] = int(sum(r["MiShL"]["bic"] < r["M1Sh"]["bic"] for r in R))
    out["beh"] = dict(MiShL=g(R, "own_MiShL"), M1Sh=g(R, "own_M1Sh")); rng = np.random.default_rng(105); bs = []
    for _ in range(2000):
        i = rng.integers(0, n, n); B = [R[j] for j in i]; bs.append(g(B, "own_MiShL") - g(B, "own_M1Sh"))
    out["beh_ci"] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    P1 = out["dBIC_MiShL_vs"]["M1Sh"] < -bar and out["n_better_than_M1Sh"] > n/2; P2 = all(v <= -bar for k, v in out["dBIC_MiShL_vs"].items() if k != "M1Sh")
    P3 = out["beh_ci"][0] <= 0; out["P"] = dict(P1=P1, P2=P2, P3=P3); out["verdict"] = "CONFIRMED" if (P1 and P3) else "NOT CONFIRMED"
    out["c_median"] = float(np.median([r["MiShL"]["c"] for r in R])); out["sec"] = time.time() - t0
    json.dump(dict(summary=out, R=R), open(os.path.join(HERE, f"seal105_{half}.json"), "w")); print(json.dumps(out, indent=1), flush=True)
