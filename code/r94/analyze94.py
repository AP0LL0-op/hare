import sys, json, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
SETS = D.SETS; S7 = SETS[:7]; VS = ("Madd", "Msat", "Gadd", "Gsat"); BAR = 1926
R = json.load(open("fits94.json")); S = json.load(open("sims94.json"))
T = {v: sum(r[v]["bic"] for r in R) for v in VS}
def dd(x, y): return dict(total=float(T[x] - T[y]), by_set={w: float(sum(r[x]["bic"] - r[y]["bic"] for r in R if r["w"] == w)) for w in SETS}, share=float(np.mean([r[x]["bic"] < r[y]["bic"] for r in R])))
F91 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d91/fits91.json"))}
U = sum(F91[(r["w"], r["id"])]["U"]["bic"] for r in R)
out = dict(T=T, vsU={v: float(T[v] - U) for v in VS}, shape_add=dd("Gadd", "Madd"), shape_sat=dd("Gsat", "Msat"), noise_G=dd("Gsat", "Gadd"), noise_M=dd("Msat", "Madd"))
sa, ss = out["shape_add"]["total"], out["shape_sat"]["total"]
out["v_shape"] = "graded" if sa <= -BAR and ss <= -BAR else "coin flip" if sa >= BAR and ss >= BAR else "mixed/tie"
ng = out["noise_G"]["total"]
out["v_noise"] = ("saturating" if ng <= -BAR else "additive" if ng >= BAR else "tie") + (" (not interpreted: coin flip supported)" if out["v_shape"] == "coin flip" else "")
out["bins"] = {k: [float(sum(r[x]["bins"][b] - r[y]["bins"][b] for r in R)) for b in range(3)] for k, (x, y) in dict(G_M_add=("Gadd", "Madd"), G_M_sat=("Gsat", "Msat"), sat_add_G=("Gsat", "Gadd"), sat_add_M=("Msat", "Madd")).items()}
best = min(VS, key=T.get); out["best"] = best
def g(rs, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
by = {w: [r for r in S if r["w"] == w] for w in SETS}
grp = lambda key, B=by: float(np.mean([g(B[w], key, w) for w in S7]))
# M1S-h reference behavior from D93 sims (same people, same matched knobs; key one_U / pop_U)
S93 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d93/sims93.json"))}
for r in S: r["one_U"] = S93[(r["w"], r["id"])]["one_U"]; r["pop_U"] = S93[(r["w"], r["id"])]["pop_U"]
out["beh"] = {v: dict(shared=grp("one_" + v), pop=grp("pop_" + v)) for v in VS + ("U",)}
rng = np.random.default_rng(94); bs = {v: [] for v in VS}; bp = {v: [] for v in VS}
for _ in range(1000):
    B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS}; s0, p0 = grp("one_U", B), grp("pop_U", B)
    for v in VS: bs[v].append(grp("one_" + v, B) - s0); bp[v].append(grp("pop_" + v, B) - p0)
ci = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]
out["ci_shared"] = {v: ci(bs[v]) for v in VS}; out["ci_pop"] = {v: ci(bp[v]) for v in VS}
out["v_beh"] = "pass" if out["ci_shared"][best][0] <= 0 else "fail"
json.dump(out, open("summary94.json", "w"), indent=1)
print("totals vs M1S-h:", {v: round(x) for v, x in out["vsU"].items()})
for k in ("shape_add", "shape_sat", "noise_G", "noise_M"): x = out[k]; print(k, round(x["total"]), "share", round(x["share"], 2), {w: round(y) for w, y in x["by_set"].items()})
print("bins (<.1, .1-.5, >=.5) dLL (+ = first model better):", {k: [round(b) for b in x] for k, x in out["bins"].items()})
print("beh", {k: {kk: round(vv, 2) for kk, vv in x.items()} for k, x in out["beh"].items()})
print("CI shared", {k: [round(a, 2) for a in x] for k, x in out["ci_shared"].items()}); print("CI pop", {k: [round(a, 2) for a in x] for k, x in out["ci_pop"].items()})
print("best", best, "| SHAPE:", out["v_shape"], "| NOISE:", out["v_noise"], "| BEH:", out["v_beh"])
