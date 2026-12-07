# TRIMMED rebuild (R52): data loaders + flatten verbatim from snapshot.
import sys, os, re, glob, json, numpy as np, pandas as pd, scipy.io as sio
import warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/bc/r28"); sys.path.insert(0, "/home/claude/bc/r31")
from fit28 import npdf, A, QG, F0
import data31
G = json.load(open("/home/claude/bc/r30/group30.json")); BE, C, PO = G["be"], G["c"], G["po"]
TP = np.array([0, .1, .25, .5, .75, 1., 1.5, 2.]); LP = (0, .01, .02, .05, .1, .15, .2, .3, .4, .5)
wrap = lambda x: (np.asarray(x, float) + 180.) % 360. - 180.
def runs_2021():
    out = []
    for sd in sorted(glob.glob("/home/claude/bc/nassar21_untrusted/x/Brain2021Code/realSubjects/Normal Controls/*")):
        files = [f for f in glob.glob(sd + "/*cloud_*.mat") if "topsDataLog" not in f]
        files.sort(key=lambda f: re.search(r"(\d{8}T\d{6})", f).group(1)); seq = []
        for f in files:
            ctx = "CP" if "_cp_" in f else "OB"; s = np.atleast_1d(sio.loadmat(f, squeeze_me=True, struct_as_record=False)["statusData"])
            o = np.array([float(np.atleast_1d(x.currentOutcome)[0]) for x in s]); p = np.array([float(np.atleast_1d(x.currentPrediction)[0]) for x in s])
            blk = np.array([float(np.atleast_1d(x.currentBlock)[0]) for x in s]); cuts = np.r_[0, np.where(np.diff(blk) != 0)[0] + 1, len(s)]
            for a, b in zip(cuts[:-1], cuts[1:]):
                if b - a >= 10: seq.append(dict(ctx=ctx, d=o[a:b-1] - p[a:b-1], y=p[a+1:b] - p[a:b-1], sig=20., H=.125))
        out.append(dict(id=os.path.basename(sd), seq=seq, U=1/300., z0=1.5, rng=300.))
    return out
def runs_2019():
    out = []
    for f in sorted(glob.glob("/home/claude/bc/nbf_untrusted/x/cannonBehavData_forDryad/ADL_*.mat")):
        m = sio.loadmat(f, squeeze_me=True, struct_as_record=False); seq = []
        for k, d in m.items():
            if k.startswith("__"): continue
            ctx = "CP" if k.startswith("DataCP") else "OB"
            o, p, bl, sg, ts = (np.atleast_1d(getattr(d, x)).astype(float) for x in ("outcome", "pred", "block", "sigma", "timestampOnset"))
            for b in np.unique(bl):
                kk = bl == b
                if kk.sum() < 10: continue
                oo, pp = o[kk], p[kk]; seq.append(dict(ctx=ctx, d=wrap(oo[:-1] - pp[:-1]), y=wrap(pp[1:] - pp[:-1]), sig=float(sg[kk][0]), H=.153 if ctx == "CP" else .145, t0=float(ts[kk][0])))
        seq.sort(key=lambda r: r["t0"]); out.append(dict(id=os.path.basename(f)[:-4], seq=seq, U=1/360., z0=1., rng=360.))
    return out
def runs_loosen(sess):
    D = pd.read_csv(f"/home/claude/bc/loosen_untrusted/{sess}.csv").sort_values(["id", "nTrial"]); out = []
    for pid, g in D.groupby("id"):
        blk = (g.nCond.astype(str) + "_" + g.nBlock.astype(str)).values; cut = np.r_[0, np.where(blk[1:] != blk[:-1])[0] + 1, len(g)]
        o, p = g.refLoc.values.astype(float), g.buckPos.values.astype(float); seq = []
        for a, b in zip(cut[:-1], cut[1:]):
            if b - a >= 10: seq.append(dict(ctx="CP", d=wrap(o[a:b-1] - p[a:b-1]), y=wrap(p[a+1:b] - p[a:b-1]), sig=12., H=.125))
        out.append(dict(id=str(pid), seq=seq, U=1/360., z0=1., rng=360.))
    return out
def runs_bruckner(e):
    H = {1: .1, 2: .1, 3: .076}[e]; out = []
    for sid, D, keepc in data31.raw(e):
        nb = D.new_block.fillna(0).values == 1; cond = D.cond.values; start = np.r_[True, nb[1:] | (cond[1:] != cond[:-1])]; seg = np.cumsum(start)
        x, b, s = D.x_t.values.astype(float), D.b_t.values.astype(float), D.sigma.values.astype(float)
        vis = D.v_t.values == 1 if "v_t" in D else np.zeros(len(D), bool); seq = []
        for gg in np.unique(seg):
            k = np.where(seg == gg)[0]
            if not keepc[k[0]] or len(k) < 10: continue
            seq.append(dict(ctx="CP", d=x[k[:-1]] - b[k[:-1]], y=b[k[1:]] - b[k[:-1]], sig=s[k[:-1]], H=H, vis=vis[k[:-1]]))
        if seq: out.append(dict(id=f"e{e}_{sid}", seq=seq, U=1/300., z0=1.5, rng=300.))
    return out
DATA = {"controls": runs_2021, "2019": runs_2019, "pt1": lambda: runs_loosen("pt1"), "t2": lambda: runs_loosen("t2"),
        "b1": lambda: runs_bruckner(1), "b2": lambda: runs_bruckner(2), "b3": lambda: runs_bruckner(3)}
