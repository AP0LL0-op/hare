"""E1 feasibility 3: fraction moved vs gain (up to 6) and distance (10/30/60 away), input window 300 ms, nper 16."""
import sys, os, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from e1_feas import Bump, prm
def move(c):
    g, d = c; fr = []
    for rep in range(5):
        b = Bump(16, prm(Je=80., Ji=60., b0=.6, tin=300), 150., seed=rep); b.step(); p0 = b.step()[0]; b.step(150. + d, g); p2 = b.step()[0]; fr.append((p2 - p0) / d)
    return c, float(np.mean(fr)), float(np.std(fr))
if __name__ == "__main__":
    with Pool(2) as p:
        for c, m, s in p.map(move, list(itertools.product([.3, 1., 2., 4., 6.], [10., 30., 60.]))):
            print(f"g {c[0]:.1f} distance {c[1]:.0f}: fraction moved {m:.2f} (SD {s:.2f})")
