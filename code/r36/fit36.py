# TRIMMED rebuild (R52): flatten_b + CIRC verbatim.
import sys, json, numpy as np
sys.path.insert(0, "/home/claude/bc/r35"); import fit35 as F
ETA = json.load(open("/home/claude/bc/r35/group35.json"))["eta_min"]
CIRC = {"controls": False, "2019": True, "pt1": True, "t2": True, "b1": False, "b2": False, "b3": False}
def flatten_b(P, circ):
    wr = F.wrap if circ else (lambda z: np.asarray(z, float))
    out = dict(d=[], y=[], ctx=[], sig=[], H=[], blk=[], ev=[], hasnext=[])
    for bi, r in enumerate(P["seq"]):
        n = len(r["d"]); m = np.ones(n, bool); m[0] = False
        if "vis" in r: m &= ~r["vis"]
        d, y = np.asarray(r["d"], float), np.asarray(r["y"], float)
        nxt_to_old = np.full(n, np.nan); nxt_to_new = np.full(n, np.nan)
        nxt_to_old[:-1] = np.abs(wr(d[1:] + y[:-1])); nxt_to_new[:-1] = np.abs(wr(d[1:] + y[:-1] - d[:-1]))
        ev = (nxt_to_new < nxt_to_old).astype(float); hn = ~np.isnan(nxt_to_old)
        for k, v in (("d", d[m]), ("y", y[m]), ("ctx", np.full(m.sum(), r["ctx"])), ("sig", np.broadcast_to(r["sig"], (n,))[m].astype(float)),
                     ("H", np.full(m.sum(), r["H"])), ("blk", np.full(m.sum(), bi)), ("ev", ev[m]), ("hasnext", hn[m])):
            out[k].append(v)
    q = {k: np.concatenate(v) for k, v in out.items()}; q.update(id=P["id"], U=P["U"], z0=P["z0"], rng=P["rng"]); return q
