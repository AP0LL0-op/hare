import json, numpy as np
R = json.load(open("decomp.json")); rng = np.random.default_rng(1)
def cat(rs, k): return np.concatenate([np.asarray(x[k], float) for x in rs])
grp = {"DEV": [x for x in R if not x["w"].startswith("seow")], "SEOW": [x for x in R if x["w"].startswith("seow")]}
def table(title, key, edges, labels, rs_by=grp):
    print(f"\n{title}  (sum 2*ll gain, + = fade better | trials | per 100 trials)")
    for nm, rs in rs_by.items():
        g = 2*cat(rs, "g"); v = cat(rs, key); line = []
        for lo, hi, lb in zip(edges[:-1], edges[1:], labels):
            m = (v >= lo) & (v < hi); line.append(f"{lb}: {g[m].sum():+6.0f} ({m.sum():6d}, {100*g[m].mean() if m.sum() else 0:+.2f})")
        print(f"  {nm:5s} " + " | ".join(line))
table("By model's expected trials since reset E", "E", [0, 1, 2, 3, 6, 1e9], ["E<1", "1-2", "2-3", "3-6", "6+"])
table("By surprise size |d|/scale", "z", [0, 1, 2, 3, 5, 1e9], ["<1", "1-2", "2-3", "3-5", "5+"])
table("By boost size (rate added by fade)", "boost", [-1, .005, .05, .15, 1.1], ["~0", ".005-.05", ".05-.15", ">.15"])
# Seow: block hazard and true trials since change
s = grp["SEOW"]; g = 2*cat(s, "g"); H = cat(s, "H"); tsc = cat(s, "tsc"); bo = cat(s, "boost")
print("\nSEOW by block hazard:")
for h in sorted(set(H)):
    m = H == h; print(f"  H={h}: gain {g[m].sum():+.0f} over {m.sum()} trials ({100*g[m].mean():+.2f}/100), mean boost {bo[m].mean():.3f}")
print("SEOW by TRUE trials since change (outcome before this update):")
for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 6), (6, 15), (15, 1e9)):
    for h in sorted(set(H)):
        m = (tsc >= lo) & (tsc < hi) & (H == h)
        if m.sum(): print(f"  tsc {lo}-{hi if hi<1e9 else '+'} H={h}: {g[m].sum():+6.0f} ({m.sum():5d} trials, {100*g[m].mean():+.2f}/100)")
# dev by set
print("\nDEV by dataset (total, per 100 trials, mean boost):")
for w in sorted({x["w"] for x in grp["DEV"]}):
    rs = [x for x in grp["DEV"] if x["w"] == w]; gg = 2*cat(rs, "g"); print(f"  {w:8s} {gg.sum():+6.0f} ({100*gg.mean():+.2f}/100) boost {cat(rs,'boost').mean():.3f} H {np.unique(cat(rs,'H')).round(3)}")
