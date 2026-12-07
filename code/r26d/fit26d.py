# TRIMMED rebuild (R52): profile4 verbatim.
import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r25")
from fit25 import BINS
def profile4(d, y, sig, ctx):
    out = []
    for c in ("CP", "OB"):
        for lo, hi in BINS:
            k = (ctx == c) & (np.abs(d)/sig >= lo) & (np.abs(d)/sig < hi) & (d != 0)
            if k.sum() < 3: out += [np.nan]*4; continue
            r = y[k]/d[k]; z = np.abs(y[k]) < .5
            out += [np.mean(z), np.mean(~z & (r < 0)), np.mean(~z & (r >= 0) & (r <= .8)), np.mean(~z & (r > .8))]
    return np.array(out)
