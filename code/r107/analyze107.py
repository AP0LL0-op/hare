import sys, json, numpy as np, warnings; warnings.filterwarnings("ignore")
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
X = json.load(open("results107.json")); R, OB, tb = X["R"], X["own_best"], X["best"]
A2 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/r99/results99.json"))}
RS = {(r["w"], r["id"]): r["rbo"]["bic"] for r in json.load(open("/home/claude/bc/r104/results104b.json"))}
SE = {}
for h in "AB":
    for r in json.load(open(f"/home/claude/bc/r105/seal105_{h}.json"))["R"]: SE[r["id"]] = r
R6 = json.load(open("/home/claude/bc/r106/results106.json"))["R"]
H96 = {(r["w"], r["id"]): r["h"] for r in json.load(open("/home/claude/bc/d96/sims96.json"))}
dev = [k for k, r in enumerate(R) if r["src"] == "dev"]; sw = [k for k, r in enumerate(R) if r["src"] == "seow"]
mish = lambda k: A2[(R[k]["w"], R[k]["id"])]["AS2"] if R[k]["src"] == "dev" else SE[R[k]["id"]]["MiShL"]
rbos = lambda k: RS[(R[k]["w"], R[k]["id"])] if R[k]["src"] == "dev" else SE[R[k]["id"]]["RBOS"]["bic"]
out = dict(tb=tb)
for name, idx in (("dev", dev), ("seow", sw), ("all", dev + sw)):
    out[name] = dict(n=len(idx), PB=float(sum(R[k]["PB"]["bic"] - mish(k)["bic"] for k in idx)), TB={g: float(sum(R[k][g]["bic"] - mish(k)["bic"] for k in idx)) for g in R[0] if g.startswith("TB")},
                     RBOS=float(sum(rbos(k) - mish(k)["bic"] for k in idx)), R106=float(sum(R6[k]["MD1_05"]["bic"] - mish(k)["bic"] for k in idx)),
                     PB_share=float(np.mean([R[k]["PB"]["bic"] < mish(k)["bic"] for k in idx])), g_dist={str(g): int(sum(R[k]["PB"]["g"] == g for k in idx)) for g in (0., .25, .5, 1., 2.)})
def prof(k, key):
    r = R[k]; base = dict(h=H96[(r["w"], r["id"])], m=A2[(r["w"], r["id"])]["own_AS2"]) if r["src"] == "dev" else dict(h=SE[r["id"]]["h"], m=SE[r["id"]]["own_MiShL"])
    base["b"] = OB[k][key]; return base
def g(rows, key, nc): return float(np.nanmean(np.abs(np.nanmean([x[key] for x in rows], 0) - np.nanmean([x["h"] for x in rows], 0))[:nc])*100)
S7 = D.SETS[:7]; rng = np.random.default_rng(107)
for key in ("PB", "TB"):
    bd = {w: [prof(k, key) for k in dev if R[k]["w"] == w] for w in S7}; gd = lambda B, kk: float(np.mean([g(B[w], kk, 24 if w in ("controls", "2019") else 12) for w in S7]))
    bs = [gd({w: [bd[w][j] for j in rng.integers(0, len(bd[w]), len(bd[w]))] for w in S7}, "b") - gd({w: bd[w] for w in S7}, "m") for _ in range(0)]
    bs = []
    for _ in range(1000):
        B = {w: [bd[w][j] for j in rng.integers(0, len(bd[w]), len(bd[w]))] for w in S7}; bs.append(gd(B, "b") - gd(B, "m"))
    out["dev"][key + "_beh"] = dict(best=gd(bd, "b"), mish=gd(bd, "m"), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
    sp = [prof(k, key) for k in sw]; bs = []
    for _ in range(1000):
        B = [sp[j] for j in rng.integers(0, len(sp), len(sp))]; bs.append(g(B, "b", 12) - g(B, "m", 12))
    out["seow"][key + "_beh"] = dict(best=g(sp, "b", 12), mish=g(sp, "m", 12), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
ok = lambda s, key: out[s][key + "_beh"]["ci"][0] <= 0
PB_ok = out["all"]["PB"] <= -2*1400 and out["seow"]["PB"] <= -2*437 and out["seow"]["PB"] < out["seow"]["RBOS"] and ok("dev", "PB") and ok("seow", "PB")
TBs, TBd = out["seow"]["TB"][tb], out["dev"]["TB"][tb]
TB_ok = TBs <= -2*437 and TBs < out["seow"]["RBOS"] and TBd <= 2*963 and ok("dev", "TB") and ok("seow", "TB")
out["verdict"] = dict(PB="supported" if PB_ok else "not supported", TB="supported" if TB_ok else "not supported")
# physiology check
L1 = {R[k]["id"]: R[k]["PB"] for k in dev if R[k]["w"] == "pt1"}; L2 = {R[k]["id"]: R[k]["PB"] for k in dev if R[k]["w"] == "t2"}; ids = sorted(set(L1) & set(L2))
x = np.array([L1[i]["g"] for i in ids]); y = np.array([L2[i]["g"] for i in ids]); bs = []
for _ in range(2000):
    j = rng.integers(0, len(ids), len(ids)); bs.append(spearmanr(x[j], y[j])[0])
out["retest_g"] = dict(n=len(ids), rho=float(spearmanr(x, y)[0]), ci=[float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))])
allk = dev + sw; gg = [R[k]["PB"]["g"] for k in allk]
out["g_corr"] = {t: float(spearmanr(gg, [R[k]["PB"][t] for k in allk])[0]) for t in ("a", "th", "floor", "pi0", "c")}
json.dump(out, open("summary107.json", "w"), indent=1)
for s in ("dev", "seow", "all"): x_ = out[s]; print(s, "PB", round(x_["PB"]), "share", round(x_["PB_share"], 2), "| TB", {k: round(v) for k, v in x_["TB"].items()}, "| RBO-S", round(x_["RBOS"]), "| R106", round(x_["R106"]), "| g", x_["g_dist"])
for s in ("dev", "seow"): print(s, "beh PB", {k: (round(v, 2) if not isinstance(v, list) else [round(a, 2) for a in v]) for k, v in out[s]["PB_beh"].items()}, "TB", {k: (round(v, 2) if not isinstance(v, list) else [round(a, 2) for a in v]) for k, v in out[s]["TB_beh"].items()})
print("retest g", out["retest_g"]); print("g corr", {k: round(v, 2) for k, v in out["g_corr"].items()}); print("best TB", tb, "VERDICT", out["verdict"])
