"""D1 feasibility: bistable LIF pools. (1) up/down rates and stability with no input; (2) flip probability per pulse."""
import ctypes, numpy as np, os, sys, time
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); lib = ctypes.CDLL(os.path.join(D, "nmpool.so"))
Pd = ctypes.POINTER(ctypes.c_double); Pi = ctypes.POINTER(ctypes.c_int)
lib.nm_pools.argtypes = [ctypes.c_int, ctypes.c_int, Pd, Pi, Pd, ctypes.c_int, ctypes.c_int, Pd, ctypes.c_uint64, Pd]
class Net:
    def __init__(s, P, n, prm, seed=0, up_frac=.5):
        s.P, s.n = P, n; s.prm = np.array(prm, float); rng = np.random.default_rng(seed)
        s.V = rng.uniform(0, .5, P * n); s.ref = np.zeros(P * n, np.int32); s.sp = np.zeros(P); s.sp[: int(P * up_frac)] = .04
        s.k = 0; s.seed = seed
    def step(s, nu, nd):
        out = np.zeros(s.P); s.k += 1
        lib.nm_pools(s.P, s.n, s.V.ctypes.data_as(Pd), s.ref.ctypes.data_as(Pi), s.sp.ctypes.data_as(Pd), int(nu), int(nd),
                     s.prm.ctypes.data_as(Pd), ctypes.c_uint64(s.seed * 100003 + s.k), out.ctypes.data_as(Pd)); return out
def prm(T=1000, tm=20., ts=100., J=25., b0=.5, bsp=.2, sg=.3, Au=2., Ad=2., pw=20, tin=300, tr=2, mis=0., Ks=0., pwd=20):
    return [T, tm, ts, J, b0, bsp, sg, Au, Ad, pw, tin, tr, mis, Ks, pwd]
if __name__ == "__main__":
    for J in (15., 25., 35.):
        for sg in (.2, .3, .45):
            net = Net(50, 20, prm(J=J, sg=sg)); t = time.time()
            rates = []; ups = []
            for k in range(30):
                o = net.step(0, 0); r = o / (20 * 1.0); rates.append(r); ups.append((r > 10).mean())
            r = np.array(rates); print(f"J {J} sg {sg}: up frac start .5 -> after 30 trials {ups[-1]:.2f}; up-pool rate {r[-1][r[-1]>10].mean() if (r[-1]>10).any() else 0:.1f} Hz, down {r[-1][r[-1]<=10].mean() if (r[-1]<=10).any() else 0:.2f} Hz  ({(time.time()-t)/30*1000:.1f} ms/trial)")
