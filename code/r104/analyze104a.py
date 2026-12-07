import json, numpy as np, collections
from scipy.stats import spearmanr
R = json.load(open("results104a.json")); assert len(R) == 963
A2 = {(r["w"], r["id"]): r["AS2"]["bic"] for r in json.load(open("results99.json"))}
U = {(r["w"], r["id"]): r["U"]["bic"] for r in json.load(open("/home/claude/bc/d91/fits91.json"))}
d_mish = sum(r["rbo"]["bic"] - A2[(r["w"], r["id"])] for r in R); d_u = sum(r["rbo"]["bic"] - U[(r["w"], r["id"])] for r in R)
share = np.mean([r["rbo"]["bic"] < A2[(r["w"], r["id"])] for r in R])
rec = {k: float(spearmanr([r["rbo"][k] for r in R], [r["rec"][k] for r in R])[0]) for k in ("H", "k", "c", "pi0")}
M = [r for r in R if "mr_rbo_data" in r]; mr1 = np.mean([r["mr_rbo_data"]["rbo"] < r["mr_rbo_data"]["mish"] for r in M]); mr2 = np.mean([r["mr_mish_data"]["mish"] < r["mr_mish_data"]["rbo"] for r in M])
edge = {k: float(np.mean([r["rbo"][k] in e for r in R])) for k, e in (("H", (.02, .9)), ("k", (.5, 5.)), ("c", (.15, 1.5)))}
gate = all(rec[k] >= .7 for k in ("H", "k", "c")) and mr1 >= .8 and mr2 >= .8
out = dict(dBIC_vs_MiShL=float(d_mish), dBIC_vs_M1Sh=float(d_u), share_better_than_MiShL=float(share), recovery=rec, n_mr=len(M), mr_rbo=float(mr1), mr_mish=float(mr2), edge_share=edge,
           by_set={w: float(sum(r["rbo"]["bic"] - A2[(r["w"], r["id"])] for r in R if r["w"] == w)) for w in sorted({r["w"] for r in R})}, gate="PASS" if gate else "FAIL")
json.dump(out, open("summary104a.json", "w"), indent=1); print(json.dumps(out, indent=1))
