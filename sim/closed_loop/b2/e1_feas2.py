"""E1 feasibility 2: drift vs neurons per position; bump width; fraction moved toward an outcome 30 away per trial vs gain g."""
import sys, os, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from e1_feas import Bump, prm, cg
def hold(c):
    Je, Ji, nper = c; b = Bump(nper, prm(Je=Je, Ji=Ji, b0=.6), 150.); pos = [b.step()[0] for _ in range(80)]
    return c, float(np.std(np.diff(pos))), pos[-1] - pos[0]
def move(c):
    Je, Ji, nper, g = c; fr = []
    for rep in range(6):
        b = Bump(nper, prm(Je=Je, Ji=Ji, b0=.6), 150., seed=rep); b.step(); p0 = b.step()[0]; p1 = b.step(180., g)[0]; p2 = b.step()[0]; fr.append((p2 - p0) / 30.)
    return c, float(np.mean(fr)), float(np.std(fr))
if __name__ == "__main__":
    with Pool(2) as p:
        for c, sd, dr in p.map(hold, [(Je, Ji, n) for Je, Ji in ((80., 60.), (120., 100.)) for n in (8, 16)]):
            print(f"Je {c[0]} Ji {c[1]} nper {c[2]}: per-trial drift SD {sd:.2f}, net drift over 80 trials {dr:+.1f}")
        for c, m, s in p.map(move, [(80., 60., 8, g) for g in (.05, .1, .2, .4, .8, 1.6)]):
            print(f"Je {c[0]} Ji {c[1]} nper {c[2]} g {c[3]}: fraction moved toward outcome {m:.2f} (SD {s:.2f})")
