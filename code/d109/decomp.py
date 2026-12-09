# Exploratory: where (which trials) does the post-change fade (R106 MD1_05) gain over Mish? Each model at its own fitted settings.
import sys, json, csv, numpy as np, time
from multiprocessing import Pool
BC = "/home/apollo/biological computing/r106run/bc"
for d in ("r106", "r99", "r84"): sys.path.insert(0, f"{BC}/{d}")
import data84 as D, swap106 as F, swap99 as M
W = D.W; TP = list(M.TP); F0 = list(M.F0)
def wrap(z): return (np.asarray(z, float) + 180.) % 360. - 180.
def load_seow(half):
    f = f"{BC}/r105/" + ("halfA.csv" if half == "A" else "halfB_sealed.csv"); by = {}
    for r in csv.DictReader(open(f)): by.setdefault(r["id"], []).append(r)
    P = []
    for sid in sorted(by):
        R = sorted(by[sid], key=lambda r: int(r["nTrial"])); seq = []; cps = []
        for blk in sorted({int(r["nBlock"]) for r in R}):
            B = [r for r in R if int(r["nBlock"]) == blk]
            if len(B) < 10: continue
            o = np.array([float(r["refLoc"]) for r in B]); b = np.array([float(r["buckPosR"]) for r in B]); cp = np.array([int(r["changePoint"]) for r in B])
            seq.append(dict(ctx="CP", d=wrap(o[:-1] - b[:-1]), y=wrap(b[1:] - b[:-1]), sig=np.full(len(o) - 1, 12.), H=float(B[0]["hazRate"])))
            tsc = np.zeros(len(o)); c = 99
            for t in range(len(o)):
                c = 0 if cp[t] else c + 1; tsc[t] = c
            cps.append(tsc[:-1][1:])  # flatten_b drops the first trial of each block
        x = dict(id=sid, seq=seq, U=1/360., z0=1., rng=360.); p = W.add_dists(x, W.F6.flatten_b(x, True), True); p["w"] = "seow" + half
        p["tsc"] = np.concatenate(cps) if cps else np.zeros(0); P.append(p)
    return P
def tll(L, k): return L[k["pi0"]][TP.index(k["th"]), F0.index(k["floor"])]
def job(x):
    p, km, kf = x
    sh, qt, r = M.learn(p, km["a"]); lm = tll(M.lik(p, km["a"], sh, qt, r, km["c"]), km)
    sh2, qt2, r2 = M.learn(p, kf["a"]); at = F.rate(kf["a"], qt2*r2, "MD1_05"); lf = tll(F.lik(p, kf["a"], sh2, qt2, r2, kf["c"], at), kf)
    Dm = qt*r; E = np.empty(len(Dm)); e = 1e6
    for t in range(len(Dm)): E[t] = e; e = Dm[t] + (1 - Dm[t])*(e + 1)
    return dict(w=p["w"], id=p["id"], a=km["a"], g=(lf - lm).tolist(), E=E.tolist(), H=np.asarray(p["H"], float).tolist(),
                z=(np.abs(p["d"])/sh).tolist(), tsc=p.get("tsc", np.full(len(lm), -1.)).tolist() if "tsc" in p else [-1.]*len(lm), boost=(at - kf["a"]).tolist())
if __name__ == "__main__":
    r99 = {(r["w"], r["id"]): r["AS2"] for r in json.load(open(f"{BC}/../../r104run/bc/r104/results99.json"))}
    r106 = {(r["w"], r["id"]): r["MD1_05"] for r in json.load(open(f"{BC}/r106/results106.json"))["R"]}
    sm = {}
    for h in "AB":
        for r in json.load(open(f"/home/apollo/biological computing/r105run/bc/r105/seal105_{h}.json"))["R"]: sm[("seow"+h, r["id"])] = r["MiShL"]
    P = D.load_all(); jobs = []
    for w in D.SETS:
        for p in P[w]: jobs.append((p, r99[(w, p["id"])], r106[(w, p["id"])]))
    for h in "AB":
        for p in load_seow(h): jobs.append((p, sm[(p["w"], p["id"])], r106[(p["w"], p["id"])]))
    if len(sys.argv) > 1: jobs = jobs[:int(sys.argv[1])] + jobs[-int(sys.argv[1]):]
    t0 = time.time()
    with Pool(2) as pool: R = pool.map(job, jobs, chunksize=4)
    print(len(R), "people", round(time.time() - t0), "s"); json.dump(R, open("decomp.json", "w"))
