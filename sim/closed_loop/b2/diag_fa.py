"""Diag for B3.1 proposal: is B3's cost false alarms (lumpy fields) or slow detection (fat tails)? Fresh-population share on change vs no-change trials."""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from multiprocessing import Pool
from agent20 import run_bank3
from dev_bench import DEV
B21 = dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.)
def job(a):
    j, i, nm = a; s = DEV[j][i]; lg = []
    kw = dict(setbump=True, qmin=1e-300, corr="v") if nm == "B2.1" else dict(a1=0., a2=.5, qmin=1e-30, corr="syn")
    P = run_bank3(s[0], lif=B21, log=lg, **kw); pc = np.array([d['sh'][-1] for d in lg]); cp = s[2]
    since = np.zeros(len(cp), int); c = 0
    for t in range(len(cp)): c = 0 if cp[t] else c + 1; since[t] = c
    e = np.abs(P - s[1])
    return nm, pc[cp & (np.arange(len(cp)) > 0)].tolist(), pc[since > 5].tolist(), e[(since >= 1) & (since <= 5)].tolist(), e[since > 20].tolist()
if __name__ == "__main__":
    jobs = [(j, i, nm) for nm in ("B2.1", "B3") for j in range(len(DEV)) for i in range(3)]
    with Pool(os.cpu_count()) as p: R = p.map(job, jobs)
    for nm in ("B2.1", "B3"):
        rr = [r for r in R if r[0] == nm]; ch = np.concatenate([r[1] for r in rr]); st = np.concatenate([r[2] for r in rr])
        print(f"{nm}: fresh share on change trials mean {ch.mean():.3f} (miss rate <.2: {(ch < .2).mean():.3f}) | stable trials mean {st.mean():.4f} (false alarm >.2: {(st > .2).mean():.4f}) | err after change {np.mean(np.concatenate([r[3] for r in rr])):.2f} calm {np.mean(np.concatenate([r[4] for r in rr])):.2f}")
