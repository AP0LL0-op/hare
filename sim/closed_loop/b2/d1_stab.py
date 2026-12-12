"""D1 stability sweep: spontaneous flips per pool per trial with no input (start half up), 150 trials, 50 pools x 20 neurons."""
import sys, os, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from d1_feas import Net, prm
def run(c):
    J, b0, sg, Ks = c; net = Net(50, 20, prm(J=J, b0=b0, sg=sg, Ks=Ks)); prev = None; fl = 0; rates = []
    for k in range(150):
        r = net.step(0, 0) / 20.; up = r > 5
        if prev is not None: fl += (up != prev).sum()
        prev = up; rates.append(r)
    r = np.array(rates[-1]); return c, fl / (50 * 149), up.mean(), r[up].mean() if up.any() else 0, r[~up].mean() if (~up).any() else 0
if __name__ == "__main__":
    C = list(itertools.product([60., 80., 110.], [.4, .5], [.12, .15], [.015, .025]))
    with Pool(2) as p: R = p.map(run, C)
    R = sorted(R, key=lambda z: (abs(z[2] - .5) > .15, z[1]))
    for c, fl, upf, ru, rd in R[:14]: print(f"J {c[0]:4.0f} b0 {c[1]:.2f} sg {c[2]:.2f} Ks {c[3]:.2f} | flips/pool/trial {fl:.4f} | up frac {upf:.2f} | up {ru:5.1f} Hz down {rd:4.2f} Hz")
