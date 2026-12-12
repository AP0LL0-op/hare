"""D1 round 3: remove marginal pools (higher J, smaller bias spread). q_up, q_dn and spontaneous drift (0, +-0.5%, -5%)."""
import sys, os, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from d1_feas import Net, prm
def B(J, bsp): return dict(J=J, b0=.40, bsp=bsp, sg=.12, Ks=.01, Au=2., Ad=4., pw=50, pwd=300, tin=300)
def qflip(c):
    J, bsp = c; out = []
    for start, nu, nd in ((0., 1, 0), (1., 0, 1)):
        fl = 0; net = Net(50, 40, prm(**B(J, bsp)), seed=1, up_frac=start)
        for k in range(2): net.step(0, 0)
        for k in range(40):
            r0 = net.step(0, 0) / 40 > 5; r1 = net.step(nu, nd) / 40 > 5; fl += min((r1 != r0).sum(), 1)
        out.append(fl / 40)
    return c, out
def spont(c):
    J, bsp, m = c; net = Net(50, 40, prm(**B(J, bsp), mis=m), seed=2); prev = None; fl = 0
    for k in range(300):
        up = net.step(0, 0) / 40 > 5
        if prev is not None: fl += (up != prev).sum()
        prev = up
    return c, fl / (50 * 299), up.mean()
if __name__ == "__main__":
    G = [(J, bsp) for J in (115., 125.) for bsp in (.05, .1)]
    with Pool(2) as p:
        for c, (qu, qd) in p.map(qflip, G): print(f"J {c[0]} bsp {c[1]}: q_up {qu:.2f}  q_dn {qd:.2f}")
        for c, fl, upf in p.map(spont, [(J, bsp, m) for J, bsp in G for m in (0., -.005, .005, -.05)]):
            print(f"J {c[0]} bsp {c[1]} mistune {c[2]:+.3f}: spontaneous flips/pool/trial {fl:.5f}, up frac {upf:.2f}")
