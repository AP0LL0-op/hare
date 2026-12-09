# Same decomposition for the fair Bayesian (RBO-S) vs Mish, Seow + dev, at each model's fitted settings.
import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/apollo/biological computing/d109"); import decomp as X
BC = X.BC; sys.path.insert(0, f"{BC}/r104"); import rbos104 as RS
def job(x):
    p, km, kb = x
    sh, qt, r = X.M.learn(p, km["a"]); lm = X.tll(X.M.lik(p, km["a"], sh, qt, r, km["c"]), km)
    at = RS.RB.alpha(p, kb["H"], kb["k"]); shb = kb["k"]*np.asarray(p["sig"], float); lb = X.tll(RS.lik(p, at, shb, kb["c"]), kb)
    return dict(w=p["w"], id=p["id"], g=(lb - lm).tolist(), alpha=at.tolist(), a=km["a"])
if __name__ == "__main__":
    r99 = {(r["w"], r["id"]): r["AS2"] for r in json.load(open(f"{BC}/../../r104run/bc/r104/results99.json"))}
    rb = {(r["w"], r["id"]): r["rbo"] for r in json.load(open(f"{BC}/../../r104run/bc/r104/results104b.json"))}
    sm = {}; sb = {}
    for h in "AB":
        for r in json.load(open(f"/home/apollo/biological computing/r105run/bc/r105/seal105_{h}.json"))["R"]: sm[("seow"+h, r["id"])] = r["MiShL"]; sb[("seow"+h, r["id"])] = r["RBOS"]
    P = X.D.load_all(); jobs = [(p, r99[(w, p["id"])], rb[(w, p["id"])]) for w in X.D.SETS for p in P[w]]
    for h in "AB": jobs += [(p, sm[(p["w"], p["id"])], sb[(p["w"], p["id"])]) for p in X.load_seow(h)]
    with Pool(2) as pool: R = pool.map(job, jobs, chunksize=4)
    json.dump(R, open("decomp_b.json", "w"))
    s = [x for x in R if x["w"].startswith("seow")]; d = [x for x in R if not x["w"].startswith("seow")]
    print("check: dev", round(2*sum(sum(x["g"]) for x in d)), "seow", round(2*sum(sum(x["g"]) for x in s)))
