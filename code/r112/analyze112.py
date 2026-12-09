"""R112 analysis (PREREG.md). Usage: python3 analyze112.py"""
import os, json, numpy as np
from scipy.stats import spearmanr
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r112"; tag = "_smoke" if os.environ.get("SMOKE") else ""
R = json.load(open(f"{HERE}/results112{tag}.json")); out = dict(n=len(R)); rng = np.random.default_rng(112)
mish = {(r["w"], r["id"]): r["AS2"]["bic"] for r in json.load(open(f"{B}/ref/results99.json"))}
rbos = {(r["w"], r["id"]): r["rbo"]["bic"] for r in json.load(open(f"{B}/ref/results104b.json"))}
for h in "AB":
    for r in json.load(open(f"{B}/ref/seal105_{h}.json"))["R"]: mish[("seow"+h, r["id"])] = r["MiShL"]["bic"]; rbos[("seow"+h, r["id"])] = r["RBOS"]["bic"]
# V2 parameter recovery (Spearman rho, fitted vs recovered), by parameter
names = {0: "hazard", 1: "LW", 3: "logUD", 4: "logUPint", 5: "UPslope", 7: "logDrift", 8: "pScale(non-update max)", 10: "CE odd", 11: "CE cp", 12: "logBinWidth(non-update width)"}
rec = {}
for j, nm in names.items():
    a = [r["N21"]["x"][r["N21"]["fit"].index(j)] for r in R if j in r["N21"]["fit"]]; b = [r["rec"]["x"][r["rec"]["fit"].index(j)] for r in R if j in r["N21"]["fit"]]
    if len(a) > 5: rec[nm] = dict(rho=float(spearmanr(a, b)[0]), n=len(a))
out["V2_param_recovery"] = rec; core = ["hazard", "LW", "logUPint", "UPslope", "pScale(non-update max)", "logBinWidth(non-update width)"]
out["V2_pass"] = all(rec[c]["rho"] >= .7 for c in core if c in rec)
# V3 model recovery
m1 = [r["mr_n21_data"] for r in R if "mr_n21_data" in r]; m2 = [r["mr_gd_data"] for r in R if "mr_gd_data" in r]
out["V3_model_recovery"] = dict(n21_data_won_by_N21=float(np.mean([x["N21"] < x["GD"] for x in m1])) if m1 else None,
                                gd_data_won_by_GD=float(np.mean([x["GD"] < x["N21"] for x in m2])) if m2 else None, n=len(m1))
out["V3_pass"] = bool(m1) and out["V3_model_recovery"]["n21_data_won_by_N21"] >= .8 and out["V3_model_recovery"]["gd_data_won_by_GD"] >= .8
out["V1_port_equivalence"] = "max |Python - original MATLAB code (Octave)| = 6.2e-15 over 6 cases incl. oddball blocks (eqtest/)"
out["joins_R111"] = out["V3_pass"]
# development comparison (reported; development data, not a confirmation)
def part(w): return "seow" if w.startswith("seow") else "dev"
def setname(w): return "seow" if w.startswith("seow") else w
cmp_ = {}
for grp in ("dev", "seow", "all"):
    q = [r for r in R if grp == "all" or part(r["w"]) == grp]
    if not q: continue
    cmp_[grp] = dict(n=len(q), GD_minus_N21=float(sum(r["GD_bic"] - r["N21"]["bic"] for r in q)), share_GD_better=float(np.mean([r["GD_bic"] < r["N21"]["bic"] for r in q])),
                     Mish_minus_N21=float(sum(mish[(r["w"], r["id"])] - r["N21"]["bic"] for r in q)), RBOS_minus_N21=float(sum(rbos[(r["w"], r["id"])] - r["N21"]["bic"] for r in q)))
for s in sorted({setname(r["w"]) for r in R}):
    q = [r for r in R if setname(r["w"]) == s]; cmp_["set_" + s] = dict(n=len(q), GD_minus_N21=float(sum(r["GD_bic"] - r["N21"]["bic"] for r in q)), share_GD_better=float(np.mean([r["GD_bic"] < r["N21"]["bic"] for r in q])))
out["dev_comparison_BIC"] = cmp_
# behavior: set-averaged group profile error (12 cells x100), N21 own-knob sims; GD reference from R110 sims (sim_BEST)
gds = {}
for ph in ("screen", "confirm"):
    f = f"{B}/r110/results110_{ph}.json"
    if os.path.exists(f):
        for r in json.load(open(f))["R2"]: gds[(r["w"], r["id"])] = r["sim_BEST"]
def gerr(rs, key):
    e = []
    for s in sorted({setname(r["w"]) for r in rs}):
        q = [r for r in rs if setname(r["w"]) == s]; e.append(np.nanmean(np.abs(np.nanmean([r[key] for r in q], 0) - np.nanmean([r["h"] for r in q], 0))[:12])*100)
    return float(np.mean(e))
for r in R: r["sim_GD"] = gds.get((r["w"], r["id"]))
beh = {}
for grp in ("dev", "seow"):
    q = [r for r in R if part(r["w"]) == grp and r["sim_GD"] is not None]
    if not q: continue
    by = {}
    for r in q: by.setdefault(setname(r["w"]), []).append(r)
    bs = []
    for _ in range(1000):
        bq = [x for s in by for x in [by[s][i] for i in rng.integers(0, len(by[s]), len(by[s]))]]; bs.append(gerr(bq, "sim_N21") - gerr(bq, "sim_GD"))
    beh[grp] = dict(N21=gerr(q, "sim_N21"), GD=gerr(q, "sim_GD"), ci_N21_minus_GD=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
out["dev_comparison_behavior"] = beh
# mechanism: N21 - GD fit by surprise size (+ = N21 better)
mech = {}
for grp in ("dev", "seow"):
    q = [r for r in R if part(r["w"]) == grp]
    if not q: continue
    g = 2*np.concatenate([r["dll"] for r in q]); z = np.concatenate([r["z"] for r in q])
    mech[grp] = {f"{lo}-{hi if hi < 1e9 else '+'}": round(float(g[(z >= lo) & (z < hi)].sum()), 1) for lo, hi in ((0, .5), (.5, 1), (1, 2), (2, 3), (3, 5), (5, 1e9))}
out["mechanism_N21_minus_GD_rawfit"] = mech
json.dump(out, open(f"{HERE}/summary112{tag}.json", "w"), indent=1); print(json.dumps(out, indent=1))
