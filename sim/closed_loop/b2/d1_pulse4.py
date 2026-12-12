"""D1 round 4: per-pulse flip probability measured on the trial AFTER the pulse (fixes the within-trial artefact). J 115 bsp .05."""
import sys, os, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from d1_feas import Net, prm
def qflip(c):
    Au, pw, Ad, pwd = c; base = dict(J=115., b0=.40, bsp=.05, sg=.12, Ks=.01, Au=Au, Ad=Ad, pw=pw, pwd=pwd, tin=300)
    out = []
    for start, nu, nd in ((0., 1, 0), (1., 0, 1)):
        fl = 0; net = Net(50, 40, prm(**base), seed=1, up_frac=start)
        for k in range(2): net.step(0, 0)
        for k in range(30):
            r0 = net.step(0, 0) / 40 > 5; net.step(nu, nd); r2 = net.step(0, 0) / 40 > 5; fl += min((r2 != r0).sum(), 1)
        out.append(fl / 30)
    return c, out
if __name__ == "__main__":
    G = [(Au, pw, Ad, pwd) for Au, pw in ((1., 30), (2., 50)) for Ad, pwd in ((2., 150), (4., 300))]
    with Pool(2) as p:
        for c, (qu, qd) in p.map(qflip, G): print(f"up A {c[0]} {c[1]} ms | down A {c[2]} {c[3]} ms: q_up {qu:.2f}  q_dn {qd:.2f}")
