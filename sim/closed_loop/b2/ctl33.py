import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from b2.benchmp import benchmp
from agent20 import run_bank3
from dev_bench import DEV
from agent19 import run_bank2
from sim1 import score
B21 = dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.)
if __name__ == "__main__":
    s = DEV[3][0]
    for corr in ("syn", "v"):
        a = run_bank3(s[0], lif=B21, setbump=True, qmin=1e-300, corr=corr); b = run_bank2(s[0], hs=.7, lif=B21)
        print(corr, "one session: agent20 setbump", score(a, s[1], s[2])[0], "agent19 B2.1", score(b, s[1], s[2])[0], "maxdiff", np.abs(a - b).max())
