# POST HOC (after seeing D93 primary results): where does B55 win/lose vs E, by fitted a; knob medians behind population behavior
import json, numpy as np
R = json.load(open("fits93.json")); K = json.load(open("knobs93.json"))
print("dBIC B55-E and B55-U by B55's fitted a (and by E's a):")
for key in ("B55", "E"):
    ab = sorted(set(r[key]["a"] for r in R))
    for a in ab:
        rs = [r for r in R if r[key]["a"] == a]
        print(f"  by {key}.a={a:.2f} n={len(rs):3d}  B55-E {sum(r['B55']['bic']-r['E']['bic'] for r in rs):8.0f}  B55-U {sum(r['B55']['bic']-r['U']['bic'] for r in rs):8.0f}  floor med B55 {np.median([r['B55']['floor'] for r in rs]):.2f} E {np.median([r['E']['floor'] for r in rs]):.2f}")
print("own-median knobs per set:")
for w in K["PK"]["U"]: print(" ", w, {v: tuple(round(K['PK'][v][w][k], 3) for k in ('a', 'th', 'floor', 'pi0')) for v in K["PK"]})
print("GU", K["GU"])
hi = [r for r in R if r["E"]["a"] >= .9]
print("a>=.9 people:", len(hi), "B55-E", round(sum(r['B55']['bic']-r['E']['bic'] for r in hi)), "share B55 better", round(np.mean([r['B55']['bic'] < r['E']['bic'] for r in hi]), 2))
