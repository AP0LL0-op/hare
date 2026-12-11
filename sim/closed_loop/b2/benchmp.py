"""Parallel version of diag3.bench2 (same numbers): runs the 270 dev sessions across all CPU cores.
Usage from a round script: per, cal = benchmp(fn, kwargs) where fn(x, **kwargs) -> predictions; fn must be importable (module-level)."""
import os, sys, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sim1 import score
from dev_bench import DEV, calm

def _job(a):
    fn, kw, j, i = a; s = DEV[j][i]; p = fn(s[0], **kw)
    return j, score(p, s[1], s[2])[0], calm(p, s[1], s[2])

def benchmp(fn, kw, procs=None):
    jobs = [(fn, kw, j, i) for j in range(len(DEV)) for i in range(len(DEV[j]))]
    with Pool(procs or os.cpu_count()) as pool: out = pool.map(_job, jobs, chunksize=4)
    per = []; cal = []
    for j in range(len(DEV)):
        e = [o[1] for o in out if o[0] == j]; c = [o[2] for o in out if o[0] == j]
        per.append(float(np.mean(e))); cal.append(float(np.nanmean(c)))
    return per, cal
