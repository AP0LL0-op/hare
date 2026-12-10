import json, numpy as np
D = "/home/apollo/biological computing/r110run/bc/d134"
A = {(r["w"], r["id"]): r for r in json.load(open(f"{D}/results134.json"))}
R = []
for r in json.load(open(f"{D}/results134c.json")):
    x = dict(A[(r["w"], r["id"])]); x.update(r); R.append(x)
print(f"D134c: {len(R)} sessions (positive = HARE v2 better)")
for m in ("SGA", "SGAq", "SGN", "SGNq"):
    dd = np.array([r[m] - r["H6"] for r in R])
    print(f"  {m:5s}  HARE better {int((dd > 0).sum())}/{len(R)}   median {np.median(dd):7.1f}   sum {dd.sum():9.0f}")
for m in ("SGA", "SGN"):
    dd = np.array([r[m + "q"] - r[m] for r in R]); print(f"  commit share helps {m}: {int((dd < 0).sum())}/{len(R)} sessions, median {np.median(dd):.1f}")
