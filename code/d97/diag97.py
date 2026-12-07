import sys, json, numpy as np, warnings; warnings.filterwarnings("ignore")
S = json.load(open("/home/claude/bc/d96/sims96.json")); SETS = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]
TY = ["hold", "wrong-way", "partial", "full"]; BN = ["small", "mid", "big"]; CX = ["CP", "OB"]
def cells(rs, key, nc):
    m = np.nanmean([r[key] for r in rs], 0)[:nc]; h = np.nanmean([r["h"] for r in rs], 0)[:nc]; return m - h
def table(rs, nc):
    out = {}
    for mdl in ("U", "E", "AS"): out[mdl] = cells(rs, "own_" + mdl, nc)
    return out
res = {}
for w in SETS:
    rs = [r for r in S if r["w"] == w]; nc = 24 if w in ("controls", "2019") else 12; T = table(rs, nc)
    idx = [(CX[i//12], BN[(i % 12)//4], TY[i % 4]) for i in range(nc)]
    res[w] = dict(idx=idx, **{k: v.tolist() for k, v in T.items()})
def agg(ws, mdl, by):
    acc = {}
    for w in ws:
        R = res[w]
        for j, (cx, bn, ty) in enumerate(R["idx"]):
            key = ty if by == "type" else bn if by == "bin" else (bn, ty)
            dU, dM = R["U"][j], R[mdl][j]
            if np.isnan(dU) or np.isnan(dM): continue
            acc.setdefault(str(key), []).append(abs(dM) - abs(dU))
    return {k: round(float(np.sum(v))*100, 2) for k, v in acc.items()}
COST = ["pt1", "b1", "b2", "b3"]; GAIN = ["2019"]
for mdl in ("AS", "E"):
    print(f"== {mdl}: change in |error| vs M1S-h (pp summed over cells; + = worse)")
    for name, ws in (("cost sets", COST), ("2019", GAIN), ("all 7", SETS[:7])):
        print(f"  {name:9s} by type {agg(ws, mdl, 'type')}  by size {agg(ws, mdl, 'bin')}")
    print("  cost sets by size×type:", agg(COST, mdl, "cell"))
print("== signed errors (model − people, pp) in cost sets, CP context, AS vs U:")
for w in COST:
    R = res[w]; print(" ", w)
    for j, (cx, bn, ty) in enumerate(R["idx"]):
        if cx == "CP": print(f"    {bn:5s} {ty:9s} U {R['U'][j]*100:+6.1f}  AS {R['AS'][j]*100:+6.1f}  E {R['E'][j]*100:+6.1f}")
# by fitted a (each person's own a under AS) — per-person profile difference, cost sets, CP cells
print("== by people's fitted a (cost sets): mean signed model−people per type, small+mid errors")
for lab, lo, hi in (("low a<=.45", 0, .46), ("mid .6-.7", .55, .75), ("high a>=.8", .79, 1.1)):
    rs = [r for r in S if r["w"] in COST and lo <= r["k_AS"]["a"] < hi]
    if not rs: continue
    out = {}
    for mdl in ("U", "AS"):
        dm = np.nanmean([np.array(r["own_" + mdl][:12]) - np.array(r["h"][:12]) for r in rs], 0)
        out[mdl] = {TY[t]: round(float(np.nanmean([dm[b*4 + t] for b in (0, 1)]))*100, 1) for t in range(4)}
    print(f"  {lab} n={len(rs)}  U {out['U']}  AS {out['AS']}")
json.dump(res, open("diag97.json", "w"))
