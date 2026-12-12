"""D1 round 2: bigger pools (n 40), lower noise, long inhibitory pulses. Per-pulse flip probability (1 pulse per trial, fresh target)
and spontaneous flips over 300 trials under J mistuning 0, +-0.5%, +-5%."""
import sys, os, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from d1_feas import Net, prm
def qflip(c):
    n, sg, Ad, pwd = c; base = dict(J=110., b0=.40, sg=sg, Ks=.01, Au=2., Ad=Ad, pw=50, pwd=pwd, tin=300)
    out = []
    for start, nu, nd in ((0., 1, 0), (1., 0, 1)):
        fl = 0; tot = 0
        net = Net(50, n, prm(**base), seed=1, up_frac=start)
        for k in range(2): net.step(0, 0)
        for k in range(40):
            r0 = net.step(0, 0) / n > 5; r1 = net.step(nu, nd) / n > 5
            ch = (r1 != r0).sum(); fl += min(ch, 1); tot += 1
        out.append(fl / tot)
    return c, out
def spont(c):
    n, sg, m = c; net = Net(50, n, prm(J=110., b0=.40, sg=sg, Ks=.01, mis=m), seed=2); prev = None; fl = 0
    for k in range(300):
        up = net.step(0, 0) / n > 5
        if prev is not None: fl += (up != prev).sum()
        prev = up
    return c, fl / (50 * 299), up.mean()
if __name__ == "__main__":
    with Pool(2) as p:
        for c, (qu, qd) in p.map(qflip, [(n, sg, Ad, pwd) for n in (40,) for sg in (.10, .12) for Ad in (2., 4.) for pwd in (150, 300)]):
            print(f"n {c[0]} sg {c[1]} Ad {c[2]} pwd {c[3]}: P(flip | up-pulse on random pool) {qu:.2f}  P(flip | down-pulse) {qd:.2f}")
        for c, fl, upf in p.map(spont, [(40, sg, m) for sg in (.10, .12) for m in (0., -.005, .005, -.05, .05)]):
            print(f"n {c[0]} sg {c[1]} mistune {c[2]:+.3f}: spontaneous flips/pool/trial {fl:.5f}, up frac after 300 {upf:.2f}")
