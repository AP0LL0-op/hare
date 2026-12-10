"""D134 summary: summed dBIC (gate variant - HARE v2; positive = HARE v2 better), people better, by dataset."""
import sys, json, numpy as np
f = sys.argv[1] if len(sys.argv) > 1 else "/home/apollo/biological computing/r110run/bc/d134/results134.json"
R = json.load(open(f)); sets = sorted({r["w"] for r in R}); out = {}
def summ(rs):
    o = dict(n=len(rs))
    for m in ("SGF", "SGA", "SGN"):
        dd = np.array([r[m] - r["H6"] for r in rs]); o[m] = dict(sum=float(dd.sum()), per=float(dd.mean()), h6_better=int((dd > 0).sum()),
            gate_rate=float(np.mean([r[m + "_gate"] for r in rs])))
    return o
out["ALL"] = summ(R)
for w in sets: out[w] = summ([r for r in R if r["w"] == w])
print(f"{'set':10s} {'n':>5s} " + " ".join(f"{m+' sum':>10s} {'H6 better':>9s}" for m in ("SGF", "SGA", "SGN")))
for w in ["ALL"] + sets:
    o = out[w]; print(f"{w:10s} {o['n']:5d} " + " ".join(f"{o[m]['sum']:10.0f} {o[m]['h6_better']:4d}/{o['n']:<4d}" for m in ("SGF", "SGA", "SGN")))
json.dump(out, open(f.replace("results134", "summary134"), "w"), indent=1); print("(positive = HARE v2 fits better than the gate variant)")
