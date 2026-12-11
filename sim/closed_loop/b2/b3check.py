"""B3 sanity: leak test, speed, and how close learned synapses are to B2.1's set bumps (Hellinger distance, per live unit)."""
import sys, os, time, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent20 import run_bank3
from dev_bench import DEV, leak
from sim1 import R
B21 = dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.)
cg = np.linspace(0, R, 100)
prof = lambda mu, sd: (lambda p: p / p.sum())(np.exp(-.5 * ((cg - mu) / sd) ** 2))
for nm, kw in [("A pure", dict(a1=0., a2=0.)), ("B a2=1", dict(a2=1.))]:
    assert leak(lambda z: run_bank3(z, lif=B21, **kw))
    H = []; t0 = time.time()
    for j in (0, 3, 14, 22):
        lg = []; run_bank3(DEV[j][0][0], lif=B21, log=lg, **kw)
        for d in lg[::5]:
            for k in np.flatnonzero(d['live']):
                b = prof(d['m'][k], np.sqrt(d['v'][k])); H.append(np.sqrt(.5 * ((np.sqrt(d['Q'][k]) - np.sqrt(b)) ** 2).sum()))
    print(f"{nm}: Hellinger learned vs set bump mean {np.mean(H):.3f} median {np.median(H):.3f}; {(time.time()-t0)/4:.2f}s/session")
