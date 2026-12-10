"""D134 + D134b combined: dBIC of each gate variant minus HARE v2 (positive = HARE v2 better), by dataset."""
import sys, json, numpy as np
D = "/home/apollo/biological computing/r110run/bc/d134"
A = {(r["w"], r["id"]): r for r in json.load(open(f"{D}/results134.json"))}
for r in json.load(open(f"{D}/results134b.json")):
    if (r["w"], r["id"]) in A: A[(r["w"], r["id"])].update(r)
R = [r for r in A.values() if "SGAS" in r]; MS = ("SGF", "SGA", "SGAS", "SGN"); out = {}
def summ(rs):
    o = dict(n=len(rs))
    for m in MS:
        dd = np.array([r[m] - r["H6"] for r in rs]); o[m] = dict(sum=float(dd.sum()), per=float(dd.mean()), h6_better=int((dd > 0).sum()))
    return o
sets = sorted({r["w"] for r in R}); out["ALL"] = summ(R)
for w in sets: out[w] = summ([r for r in R if r["w"] == w])
print(f"{'set':9s} {'n':>5s} " + " ".join(f"{m:>12s}" for m in MS) + "   (sum dBIC; H6-better count)")
for w in ["ALL"] + sets:
    o = out[w]; print(f"{w:9s} {o['n']:5d} " + " ".join(f"{o[m]['sum']:7.0f} {o[m]['h6_better']:4d}" for m in MS))
json.dump(out, open(f"{D}/summary134b.json", "w"), indent=1); print("positive = HARE v2 fits better; SGAS has 7 knobs (2 ln n charged)")
