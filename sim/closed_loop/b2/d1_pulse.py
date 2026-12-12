"""D1: flip probability per pulse for the stable setting (J110 b0 .40 sg .12 Ks .01). Down pools + up-pulses; up pools + down-pulses.
Also robustness: spontaneous flips under J mistuning +-0.5% and +-5%."""
import sys, os, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from d1_feas import Net, prm
BASE = dict(J=110., b0=.40, sg=.12, Ks=.01)
def flip(c):
    A, pw = c; res = []
    for start, nu, nd in ((0., 1, 0), (1., 0, 1)):
        fl = 0; tot = 0
        for rep in range(4):
            net = Net(50, 20, prm(**BASE, Au=A, Ad=A, pw=pw), seed=rep, up_frac=start)
            for k in range(3): net.step(0, 0)                       # settle
            r0 = net.step(0, 0) / 20. > 5
            for k in range(10):
                r1 = net.step(nu * 3, nd * 3) / 20. > 5             # 3 pulses per trial (random pools)
            fl += (r1 != r0).sum(); tot += 30
        res.append(fl / tot)
    return c, res
def mis(m):
    net = Net(50, 20, prm(**BASE, mis=m)); prev = None; fl = 0
    for k in range(150):
        up = net.step(0, 0) / 20. > 5
        if prev is not None: fl += (up != prev).sum()
        prev = up
    return m, fl / (50 * 149), up.mean()
if __name__ == "__main__":
    with Pool(2) as p:
        for c, (qu, qd) in p.map(flip, list(itertools.product([1., 2., 4., 8.], [20, 50]))):
            print(f"A {c[0]} pw {c[1]} ms: flips per pulse  up (down->up) {qu:.2f}   down (up->down) {qd:.2f}")
        for m, fl, upf in p.map(mis, [-.05, -.005, .005, .05]): print(f"mistune {m:+.3f}: spontaneous flips/pool/trial {fl:.4f}, up frac {upf:.2f}")
