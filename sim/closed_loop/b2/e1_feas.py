"""E1 feasibility: does a bump hold its position across trials (drift), and how far does input move it per trial (vs gain g)?"""
import ctypes, os, sys, itertools, numpy as np
from multiprocessing import Pool
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); lib = ctypes.CDLL(os.path.join(D, "bump.so"))
Pd = ctypes.POINTER(ctypes.c_double); Pi = ctypes.POINTER(ctypes.c_int)
lib.bump_step.argtypes = [ctypes.c_int, ctypes.c_int, Pd, Pi, Pd, Pd, Pd, ctypes.c_uint64, Pd]
Np = 100; cg = np.linspace(0, 300, Np)
class Bump:
    def __init__(s, nper, prm, x0, seed=0):
        s.n = nper; s.prm = np.array(prm, float); rng = np.random.default_rng(seed); s.rng = rng
        s.V = rng.uniform(0, .5, Np * nper); s.ref = np.zeros(Np * nper, np.int32)
        s.sp = .04 * np.exp(-.5 * ((cg - x0) / 15.) ** 2)
    def step(s, x=None, g=0.):
        pat = np.zeros(Np) if x is None else np.exp(-.5 * ((cg - x) / 9.) ** 2); p = s.prm.copy(); p[8] = g; out = np.zeros(Np)
        lib.bump_step(Np, s.n, s.V.ctypes.data_as(Pd), s.ref.ctypes.data_as(Pi), s.sp.ctypes.data_as(Pd), pat.ctypes.data_as(Pd),
                      p.ctypes.data_as(Pd), ctypes.c_uint64(int(s.rng.integers(1 << 62))), out.ctypes.data_as(Pd))
        return float(out @ cg / out.sum()) if out.sum() > 0 else np.nan, float(out.sum())
def prm(T=400, tm=20., ts=100., Je=60., we=4., Ji=40., b0=.6, sg=.15, g=0., tin=200, tr=2, Ks=.02):
    return [T, tm, ts, Je, we, Ji, b0, sg, g, tin, tr, Ks]
def hold(c):
    Je, Ji, b0, nper = c; b = Bump(nper, prm(Je=Je, Ji=Ji, b0=b0), 150.)
    pos = [b.step()[0] for _ in range(100)]; tot = b.step()[1]
    return c, pos[0], pos[-1], float(np.nanstd(np.diff(pos))), tot
if __name__ == "__main__":
    C = list(itertools.product([40., 80.], [20., 60.], [.4, .6], [4]))
    with Pool(2) as p:
        for c, p0, p1, sd, tot in p.map(hold, C): print(f"Je {c[0]} Ji {c[1]} b0 {c[2]} nper {c[3]}: pos 150 -> {p0:.1f} -> after 100 trials {p1:.1f}; step SD {sd:.2f}; spikes/trial {tot:.0f}")
