import sys, json, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
X = json.load(open("results106.json")); R, OB, best, J = X["R"], X["own_best"], X["best"], X["jobs"]
V = [k for k in R[0] if k.startswith("MD")]
A2 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/r99/results99.json"))}
RS = {(r["w"], r["id"]): r["rbo"]["bic"] for r in json.load(open("/home/claude/bc/r104/results104b.json"))}
SE = {}
for h in "AB":
    for r in json.load(open(f"/home/claude/bc/r105/seal105_{h}.json"))["R"]: SE[r["id"]] = r
H96 = {(r["w"], r["id"]): r["h"] for r in json.load(open("/home/claude/bc/d96/sims96.json"))}
dev = [k for k, r in enumerate(R) if r["src"] == "dev"]; sw = [k for k, r in enumerate(R) if r["src"] == "seow"]
mish = lambda k: A2[(R[k]["w"], R[k]["id"])]["AS2"]["bic"] if R[k]["src"] == "dev" else SE[R[k]["id"]]["MiShL"]["bic"]
rbos = lambda k: RS[(R[k]["w"], R[k]["id"])] if R[k]["src"] == "dev" else SE[R[k]["id"]]["RBOS"]["bic"]
out = {"best": best}
for name, idx in (("dev", dev), ("seow", sw)):
    out[name] = dict(n=len(idx), vs_mish={v: float(sum(R[k][v]["bic"] - mish(k) for k in idx)) for v in V}, rbos_vs_mish=float(sum(rbos(k) - mish(k) for k in idx)),
                     share_best_vs_mish=float(np.mean([R[k][best]["bic"] < mish(k) for k in idx])))
    out[name]["best_vs_rbos"] = out[name]["vs_mish"][best] - out[name]["rbos_vs_mish"]
# behavior
def prof(k, kind):
    r = R[k]
    if r["src"] == "dev": return dict(h=H96[(r["w"], r["id"])], m=A2[(r["w"], r["id"])]["own_AS2"], b=OB[k])
    s = SE[r["id"]]; return dict(h=s["h"], m=s["own_MiShL"], b=OB[k])
def g(rows, key, nc): return float(np.nanmean(np.abs(np.nanmean([x[key] for x in rows], 0) - np.nanmean([x["h"] for x in rows], 0))[:nc])*100)
rng = np.random.default_rng(106)
S7 = D.SETS[:7]; bydev = {w: [prof(k, 0) for k in dev if R[k]["w"] == w] for w in S7}
def gdev(B, key): return float(np.mean([g(B[w], key, 24 if w in ("controls", "2019") else 12) for w in S7]))
bs = []
for _ in range(1000):
    B = {w: [bydev[w][j] for j in rng.integers(0, len(bydev[w]), len(bydev[w]))] for w in S7}; bs.append(gdev(B, "b") - gdev(B, "m"))
out["dev"]["beh"] = dict(best=gdev(bydev, "b"), mish=gdev(bydev, "m"), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
sp = [prof(k, 0) for k in sw]; bs = []
for _ in range(1000):
    B = [sp[j] for j in rng.integers(0, len(sp), len(sp))]; bs.append(g(B, "b", 12) - g(B, "m", 12))
out["seow"]["beh"] = dict(best=g(sp, "b", 12), mish=g(sp, "m", 12), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
ok = all(out[s]["vs_mish"][best] <= -2*out[s]["n"] and out[s]["best_vs_rbos"] < 0 and out[s]["beh"]["ci"][0] <= 0 for s in ("dev", "seow"))
part = any(out[s]["vs_mish"][best] < 0 for s in ("dev", "seow"))
out["verdict"] = "ADOPT (provisional)" if ok else ("partial" if part else "not supported"); json.dump(out, open("summary106.json", "w"), indent=1)
for s in ("dev", "seow"):
    x = out[s]; print(s, "n", x["n"], "| vs Mish:", {v: round(y) for v, y in x["vs_mish"].items()}, "| RBO-S vs Mish", round(x["rbos_vs_mish"]), "| best vs RBO-S", round(x["best_vs_rbos"]), "| share", round(x["share_best_vs_mish"], 2))
    print("   behavior", {k: (round(v, 2) if not isinstance(v, list) else [round(a, 2) for a in v]) for k, v in x["beh"].items()})
print("best", best, "VERDICT:", out["verdict"])
