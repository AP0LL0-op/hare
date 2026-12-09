# Descriptive: on moderate surprises, are human moves all-or-none (mixture) or partial (blend)? Ratio y/d of the actual update.
import sys, json, numpy as np
sys.path.insert(0, "/home/apollo/biological computing/d109"); import decomp as X
F = {(x['w'], x['id']): x for x in json.load(open('decomp.json'))}
P = X.D.load_all(); people = [p for w in X.D.SETS for p in P[w]] + X.load_seow("A") + X.load_seow("B")
bins = [(-9, .1), (.1, .35), (.35, .65), (.65, .9), (.9, 1.15), (1.15, 9)]
for nm, sel in (("SEOW", lambda w: w.startswith("seow")), ("DEV", lambda w: not w.startswith("seow"))):
    for zlo, zhi in ((.5, 1), (1, 2), (2, 3), (5, 99)):
        rr = []
        for p in people:
            if not sel(p["w"]): continue
            z = np.asarray(F[(p["w"], p["id"])]["z"]); d, y = np.asarray(p["d"]), np.asarray(p["y"]); m = (z >= zlo) & (z < zhi) & (np.abs(d) > 1e-9)
            rr.append(y[m]/d[m])
        r = np.concatenate(rr); h = [np.mean((r >= lo) & (r < hi)) for lo, hi in bins]
        print(f"{nm:4s} surprise {zlo}-{zhi}: " + "  ".join(f"{lo if lo>-9 else '<'}..{hi if hi<9 else '>'}: {v:4.0%}" for (lo, hi), v in zip(bins, h)) + f"   (n={len(r)})")
