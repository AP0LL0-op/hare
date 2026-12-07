"""Loader for Foucault, Weber & Hunt (eLife 2026) change-point experiment -> fit35-style runs. Paddle width ignored."""
import json, glob, os, numpy as np
BASE = "/home/claude/bc/foucault_untrusted/repo/data/change-point-env"
def wrap(z): return (np.asarray(z, float) + 180.) % 360. - 180.
def runs_foucault():
    out = []
    for sd in sorted(glob.glob(f"{BASE}/sub-*")):
        sid = os.path.basename(sd)[4:]; seq = []
        files = sorted(glob.glob(f"{sd}/infer-bet_sub-{sid}_block-*.json"), key=lambda f: int(f.split("_block-")[1][:-5]))
        for f in files:
            B = json.load(open(f)); o = np.array(B["obs"], float); b = np.array(B["betloc"], float); s = np.array(B["hsd"], float)
            if len(o) < 10: continue
            seq.append(dict(ctx="CP", d=wrap(o[:-1] - b[:-1]), y=wrap(b[1:] - b[:-1]), sig=s[:-1], H=.0625))
        out.append(dict(id=sid, seq=seq, U=1/360., z0=1., rng=360.))
    return out
