import sys, json, numpy as np, warnings, collections; warnings.filterwarnings("ignore")
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
SETS = D.SETS; S7 = SETS[:7]; BAR = 1926
X = json.load(open("results102.json")); R, S, gb = X["R"], X["S"], X["gbest"]; assert len(R) == 963
A2 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/r99/results99.json"))}
H = {(r["w"], r["id"]): r["h"] for r in json.load(open("/home/claude/bc/d96/sims96.json"))}
base = sum(A2[(r["w"], r["id"])]["AS2"]["bic"] for r in R)
G = {e: float(sum(r["G"][e]["bic"] for r in R) - base) for e in R[0]["G"]}
def tot(key): return float(sum(r[key]["bic"] for r in R) - base)
def byset(key): return {w: float(sum(r[key]["bic"] - A2[(r["w"], r["id"])]["AS2"]["bic"] for r in R if r["w"] == w)) for w in SETS}
out = dict(G=G, gbest=gb, ET=tot("ET"), EP=tot("EP"), ET_by=byset("ET"), EP_by=byset("EP"), EP_minus_ET=tot("EP") - tot("ET"),
           ET_share=float(np.mean([r["ET"]["bic"] < A2[(r["w"], r["id"])]["AS2"]["bic"] for r in R])))
out["EP_eta_by_set"] = {w: dict(sorted(collections.Counter(r["EP"]["eta"] for r in R if r["w"] == w).items())) for w in SETS}
out["rho_EP_task"] = float(spearmanr([r["EP"]["eta"] for r in R], [r["ET"]["eta"] for r in R])[0])
for r in S: k = (r["w"], r["id"]); r["h"] = H[k]; r["own_AS2"] = A2[k]["own_AS2"]
by = {w: [r for r in S if r["w"] == w] for w in SETS}
def g(rs, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
grp = lambda key, B=by: float(np.mean([g(B[w], key, w) for w in S7])); rng = np.random.default_rng(102); out["beh"] = {}
for k in ("ET", "EP", "G"):
    bs = []
    for _ in range(1000):
        B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS}; bs.append(grp("own_" + k, B) - grp("own_AS2", B))
    out["beh"][k] = dict(own=grp("own_" + k), base=grp("own_AS2"), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], fou1=g(by["fou1"], "own_" + k, "fou1"), fou1_base=g(by["fou1"], "own_AS2", "fou1"))
okb = lambda k: out["beh"][k]["ci"][0] <= 0
if out["ET"] <= BAR and okb("ET") and out["EP_minus_ET"] > -BAR: v = "grounded by the task"
elif out["EP"] <= -BAR and out["EP_minus_ET"] <= -BAR and okb("EP"): v = "eta is a trait"
else: v = "stays a constant (best shared %s%s)" % (gb, "" if gb == "0.015" or G[gb] > -BAR else ", beats .015 by the bar")
out["verdict"] = v; json.dump(out, open("summary102.json", "w"), indent=1)
print("shared eta vs MiSh-L(.015):", {e: round(x) for e, x in G.items()}, "best", gb)
print("ET (task):", round(out["ET"]), "share", round(out["ET_share"], 2), {w: round(x) for w, x in out["ET_by"].items()})
print("EP (trait):", round(out["EP"]), "EP-ET", round(out["EP_minus_ET"]), {w: round(x) for w, x in out["EP_by"].items()})
print("EP eta by set:", out["EP_eta_by_set"]); print("rho(EP eta, task eta)", round(out["rho_EP_task"], 2))
print("behavior:", {k: {kk: (round(vv, 2) if not isinstance(vv, list) else [round(a, 2) for a in vv]) for kk, vv in x.items()} for k, x in out["beh"].items()})
print("VERDICT:", v)
