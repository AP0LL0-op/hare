import json, numpy as np
R = json.load(open("/home/claude/bc/d86/raw86.json")); SETS = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]
by = {w: [r for r in R if r["w"] == w] for w in SETS}
def delta(rs, key):
    C = np.sum([r[key] for r in rs], 0); H = np.sum([r["h_" + key[-1]] for r in rs], 0); out = []
    for b in range(2):
        ni, fi, no, fo = C[4*b:4*b + 4]; hni = H[4*b]
        if hni >= 20 and ni > 0 and no > 0: out.append(fi/ni - fo/no)
    return float(np.mean(out)) if out else np.nan
def stats(B, s):
    o = {}
    for w in SETS:
        dp, dn, dt = delta(B[w], "h_" + s), delta(B[w], "N_" + s), delta(B[w], "NT_" + s)
        o[w] = dict(people=dp, M1Sh=dn, NT=dt, G=abs(dp - dt) - abs(dp - dn) if np.isfinite(dp) else np.nan)
    return o
out = {}
for s in ("e", "s"):
    base = stats(by, s); rng = np.random.default_rng(86); bs = []; bp = []
    for _ in range(1000):
        B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS}; st = stats(B, s)
        bs.append(np.nanmean([st[w]["G"] for w in SETS])); bp.append(np.nanmean([st[w]["people"] for w in SETS]))
    mG = float(np.nanmean([base[w]["G"] for w in SETS])); mp = float(np.nanmean([base[w]["people"] for w in SETS]))
    ci = [float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))]
    out[s] = dict(by_set=base, mean_G=mG, ci_G=ci, mean_people=mp, ci_people=[float(np.nanpercentile(bp, 2.5)), float(np.nanpercentile(bp, 97.5))],
                  means={k: float(np.nanmean([base[w][k] for w in SETS])) for k in ("people", "M1Sh", "NT")})
e = out["e"]; out["reading"] = ("supports evidence-weighted tolerance" if e["ci_G"][0] > 0 and e["mean_people"] < 0 else
                                "NT matches better" if e["ci_G"][1] < 0 else "inconclusive")
json.dump(out, open("/home/claude/bc/d86/d86.json", "w"), indent=1)
for s in ("e", "s"):
    print(s, "meanG", round(out[s]["mean_G"], 3), out[s]["ci_G"], "people", round(out[s]["mean_people"], 3), out[s]["ci_people"], {k: round(v, 3) for k, v in out[s]["means"].items()})
    for w, v in out[s]["by_set"].items(): print("  ", w, {k: (round(x, 3) if x == x else None) for k, x in v.items()})
print("READING:", out["reading"])
