import sys, json, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
SETS = D.SETS; S7 = SETS[:7]; DEV = SETS  # BIC over all 8 dev sets (963 people)
R = json.load(open("fits93.json")); S = json.load(open("sims93.json")); K = json.load(open("knobs93.json")); bB, bL = K["bB"], K["bL"]
VS = ("E", "B45", "B55", "B65", "L09", "L11", "L13")
def g(rs, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
by = {w: [r for r in S if r["w"] == w] for w in SETS}
def grp(key, B=by): return float(np.mean([g(B[w], key, w) for w in S7]))
out = dict(bB=bB, bL=bL, n=len(R), dBIC={})
for v in VS:
    d = {w: float(sum(r[v]["bic"] - r["U"]["bic"] for r in R if r["w"] == w)) for w in SETS}
    dE = float(sum(r[v]["bic"] - r["E"]["bic"] for r in R))
    out["dBIC"][v] = dict(vsU=sum(d.values()), vsE=dE, by_set=d, shareU=float(np.mean([r[v]["bic"] < r["U"]["bic"] for r in R])), shareE=float(np.mean([r[v]["bic"] < r["E"]["bic"] for r in R])))
best = min((bB, bL), key=lambda v: out["dBIC"][v]["vsU"]); out["best"] = best
vs = [k[4:] for k in S[0] if k.startswith("one_")]
out["beh"] = {v: dict(shared=grp("one_" + v), pop=grp("pop_" + v), fou1_shared=g(by["fou1"], "one_" + v, "fou1"), fou1_pop=g(by["fou1"], "pop_" + v, "fou1")) for v in vs}
rng = np.random.default_rng(93); bs, bp = {v: [] for v in vs}, {v: [] for v in vs}
for _ in range(1000):
    B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS}
    s0, p0 = grp("one_U", B), grp("pop_U", B)
    for v in vs:
        if v != "U": bs[v].append(grp("one_" + v, B) - s0); bp[v].append(grp("pop_" + v, B) - p0)
ci = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]
out["ci_shared"] = {v: ci(bs[v]) for v in vs if v != "U"}; out["ci_pop"] = {v: ci(bp[v]) for v in vs if v != "U"}
dE, dU, lo = out["dBIC"][best]["vsE"], out["dBIC"][best]["vsU"], out["ci_shared"][best][0]
out["verdict"] = ("saturating supported" if dE <= -1926 and dU < 0 and lo <= 0 else "tie with E (prefer saturating on parsimony)" if abs(dE) < 1926 else
                  "saturating not supported" if dE >= 1926 else "beats E but behavior check fails")
out["a_median"] = {v: {w: float(np.median([r[v]["a"] for r in R if r["w"] == w])) for w in SETS} for v in ("U", "E", bB, bL)}
# implied sigma(a) vs free-c pattern (D90 t1: per-person free c; sigma = c*a), dev sets only
T1 = [t for t in json.load(open("/home/claude/bc/d90/t1.json")) if t["w"] in DEV and "fit" in t]
ab = sorted(set(t["fit"]["a"] for t in T1))
out["freec"] = {str(a): dict(n=sum(t["fit"]["a"] == a for t in T1), sig_med=float(np.median([t["fit"]["c"]*a for t in T1 if t["fit"]["a"] == a]))) for a in ab}
json.dump(out, open("summary93.json", "w"), indent=1)
for v in VS: x = out["dBIC"][v]; print(v, "vsU", round(x["vsU"]), "vsE", round(x["vsE"]), "shareU", round(x["shareU"], 2), "shareE", round(x["shareE"], 2), {w: round(y) for w, y in x["by_set"].items()})
print("best B", bB, "best L", bL, "best", best)
print("beh", {k: {kk: round(vv, 2) for kk, vv in x.items()} for k, x in out["beh"].items()})
print("CI shared", {k: [round(a, 2) for a in x] for k, x in out["ci_shared"].items()}); print("CI pop", {k: [round(a, 2) for a in x] for k, x in out["ci_pop"].items()})
print("a med", out["a_median"]); print("free c sigma by a", {a: (x["n"], round(x["sig_med"], 3)) for a, x in out["freec"].items()})
print("VERDICT:", out["verdict"])
