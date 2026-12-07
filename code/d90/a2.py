import json, numpy as np
D = json.load(open("t2.json")); R = D["R"]; PK = D["PK"]
SETS = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; AG = [.3, .45, .6, .7, .8]; CG = [0., .15, .3, .45, .6, .8, 1.0]
out = {}
for w in SETS:
    rs = [r for r in R if r["w"] == w]; M = np.array([[np.mean([r["acc"][f"{a}|{c}"] for r in rs]) for c in CG] for a in AG])
    ap = PK[w]["a"]; ia = int(np.argmin([abs(a - ap) for a in AG]))
    row = M[ia]; copt = CG[int(np.argmin(row))]; gain0 = (row[0] - row.min())/row.min()*100
    aopt = {c: AG[int(np.argmin(M[:, j]))] for j, c in enumerate(CG)}
    out[w] = dict(a_pop=ap, a_grid=AG[ia], acc_by_c=[round(x, 2) for x in row], c_opt=copt, pct_c0_worse=round(gain0, 2), a_opt_by_c=aopt,
                  pct_cost_c045=round((row[3] - row[0])/row[0]*100, 2))
for w, o in out.items(): print(w, o)
n2 = sum(.3 <= o["c_opt"] <= .6 for o in out.values()); helps = sum(o["pct_c0_worse"] >= 1 for o in out.values())
shift = np.mean([o["a_opt_by_c"][.45] - o["a_opt_by_c"][0.] for o in out.values()]); near = np.mean([abs(o["a_opt_by_c"][.45] - o["a_pop"]) for o in out.values()])
r2 = n2 >= 5 and helps >= 5; r3 = shift >= .15 and near <= .1
print(f"route2: c_opt in [.3,.6] in {n2}/8; c=0 worse by >=1% in {helps}/8 -> {'PROMISING' if r2 else 'fail'}")
print(f"route3: mean shift of optimal a (c=.45 minus c=0) {shift:+.3f}; mean |a_opt(.45) - a_pop| {near:.3f} -> {'PROMISING' if r3 else 'fail'}")
json.dump(dict(by_set=out, route2=r2, route3=r3, shift=shift, near=near), open("a2.json", "w"), indent=1, default=str)
