# Exploratory: is the post-change fade one mechanism whose visibility depends on baseline rate a?
import json, numpy as np, collections
B="/mnt/user-data/uploads/biological computing/"
r99=json.load(open(B+"r104run/bc/r104/results99.json")); r104b=json.load(open(B+"r104run/bc/r104/results104b.json"))
r106=json.load(open(B+"r106run/bc/r106/results106.json"))["R"]
sA=json.load(open(B+"r105run/bc/r105/seal105_A.json"))["R"]; sB=json.load(open(B+"r105run/bc/r105/seal105_B.json"))["R"]
mish={(r["w"],r["id"]):r["AS2"] for r in r99}; rbos={(r["w"],r["id"]):r["rbo"] for r in r104b}
for w,S in (("seowA",sA),("seowB",sB)):
    for r in S: mish[(w,r["id"])]=r["MiShL"]; rbos[(w,r["id"])]=r["RBOS"]
rows=[]
for r in r106:
    k=(r["w"],r["id"]); m=mish[k]
    rows.append(dict(w=r["w"],seow=r["w"].startswith("seow"),a=m["a"],fade=m["bic"]-r["MD1_05"]["bic"],bayes=m["bic"]-rbos[k]["bic"],aF=r["MD1_05"]["a"]))
print("n",len(rows))
for g in (False,True):
    R=[x for x in rows if x["seow"]==g]; print("SEOW" if g else "DEV", "sum fade gain(+=fade better)",round(sum(x["fade"] for x in R)),"sum bayes gain",round(sum(x["bayes"] for x in R)))
print("\nbaseline a distribution by dataset (median, IQR)")
for w in sorted({x["w"] for x in rows}):
    a=np.array([x["a"] for x in rows if x["w"]==w]); print(f"  {w:9s} n={len(a):4d} median a={np.median(a):.2f} IQR {np.percentile(a,25):.2f}-{np.percentile(a,75):.2f}")
from scipy.stats import spearmanr
print("\nSpearman: baseline a vs fade gain / Bayes gain")
for g in (False,True):
    R=[x for x in rows if x["seow"]==g]; a=[x["a"] for x in R]
    print("  SEOW" if g else "  DEV", "fade rho=%.2f p=%.2g"%spearmanr(a,[x["fade"] for x in R]), " bayes rho=%.2f p=%.2g"%spearmanr(a,[x["bayes"] for x in R]))
print("\nKey test: within the same baseline a, does the fade help dev as much as Seow? (mean gain per person, BIC; n)")
print("  a      DEV fade      SEOW fade     DEV bayes      SEOW bayes")
for a0 in sorted({x["a"] for x in rows}):
    out=[]
    for key in ("fade","bayes"):
        for g in (False,True):
            v=[x[key] for x in rows if x["seow"]==g and x["a"]==a0]; out.append(f"{np.mean(v):+7.2f} ({len(v):3d})" if v else "     -       ")
    print(f"  {a0:.2f}  {out[0]}  {out[1]}  {out[2]}  {out[3]}")
# bin
print("\nBinned a (low <=.3, mid .3-.6, high >.6): mean fade gain/person [95% bootstrap CI], share helped")
rng=np.random.default_rng(0)
for lo,hi,nm in ((0,.3,"low"),(.3,.6,"mid"),(.6,1.01,"high")):
    for g in (False,True):
        v=np.array([x["fade"] for x in rows if x["seow"]==g and lo<x["a"]<=hi])
        if len(v)==0: continue
        bs=[rng.choice(v,len(v)).mean() for _ in range(2000)]
        print(f"  {nm:4s} {'SEOW' if g else 'DEV ':4s} n={len(v):4d} mean {v.mean():+6.2f} [{np.percentile(bs,2.5):+.2f},{np.percentile(bs,97.5):+.2f}] helped {np.mean(v>0):.0%}")
json.dump(rows,open("fade_rows.json","w"))
