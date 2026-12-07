import sys, json, numpy as np, warnings, collections; warnings.filterwarnings("ignore")
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
SETS = D.SETS; S7 = SETS[:7]; BAR = 1926
X = json.load(open("results103.json")); R, S, qf, qd = X["R"], X["S"], X["qf"], X["qd"]; assert len(R) == 963
A2 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/r99/results99.json"))}
H = {(r["w"], r["id"]): r["h"] for r in json.load(open("/home/claude/bc/d96/sims96.json"))}
QL = sum(A2[(r["w"], r["id"])]["AS2"]["bic"] for r in R)
T = dict(QF={q: float(sum(r["QF"][q]["bic"] for r in R) - QL) for q in R[0]["QF"]}, QD={k: float(sum(r["QD"][k]["bic"] for r in R) - QL) for k in R[0]["QD"]},
         QT=float(sum(r["QT"]["bic"] for r in R) - QL))
f, d, t = T["QF"][qf], T["QD"][qd], T["QT"]
by = lambda get: {w: float(sum(get(r) - A2[(r["w"], r["id"])]["AS2"]["bic"] for r in R if r["w"] == w)) for w in SETS}
out = dict(T=T, qf=qf, qd=qd, QF_by=by(lambda r: r["QF"][qf]["bic"]), QT_by=by(lambda r: r["QT"]["bic"]), QT_q_by_set={w: dict(sorted(collections.Counter(r["QT"]["q"] for r in R if r["w"] == w).items())) for w in SETS})
for r in S: k = (r["w"], r["id"]); r["h"] = H[k]; r["own_AS2"] = A2[k]["own_AS2"]
bys = {w: [r for r in S if r["w"] == w] for w in SETS}
def g(rs, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
grp = lambda key, B=bys: float(np.mean([g(B[w], key, w) for w in S7])); rng = np.random.default_rng(103); out["beh"] = {}
for k in ("QF", "QT", "QD"):
    bs = []
    for _ in range(1000):
        B = {w: [bys[w][j] for j in rng.integers(0, len(bys[w]), len(bys[w]))] for w in SETS}; bs.append(grp("own_" + k, B) - grp("own_AS2", B))
    out["beh"][k] = dict(own=grp("own_" + k), base=grp("own_AS2"), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
ok = lambda k: out["beh"][k]["ci"][0] <= 0; best = min(0, f, d, t)
c1 = f <= BAR and ok("QF"); c2 = d <= best + BAR and d <= f - BAR and ok("QD"); c3 = all(t <= x - BAR for x in (0, f, d)) and ok("QT"); c4 = f >= BAR and not c2 and not c3
out["verdict"] = "q is a constant" if c1 else "q derived from noise" if c2 else "q is learned (grounded as is)" if c4 else "q is a trait" if c3 else "unresolved"
json.dump(out, open("summary103.json", "w"), indent=1)
print("shared q vs learned:", {q: round(v) for q, v in T["QF"].items()}, "best", qf); print("derived vs learned:", {k: round(v) for k, v in T["QD"].items()}, "best", qd)
print("trait vs learned:", round(t)); print("QF by set", {w: round(x) for w, x in out["QF_by"].items()}); print("QT by set", {w: round(x) for w, x in out["QT_by"].items()})
print("QT q by set", out["QT_q_by_set"]); print("behavior", {k: {kk: (round(vv, 2) if not isinstance(vv, list) else [round(a, 2) for a in vv]) for kk, vv in x.items()} for k, x in out["beh"].items()})
print("VERDICT:", out["verdict"])
