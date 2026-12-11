import sys, numpy as np; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from dev_bench import DEV
from diag3 import NAMES
from agent10log import run_hare_log
for wi in (2, 14, 16, 22, 23, 24, 0, 6):
    rates=[];Ds=[];ratio=[];fa=0;ncalm=0;taus=[];afs=[];Hs=[];Htrue=[]
    for s in DEV[wi]:
        x,mu,cp,sg=s; P,L=run_hare_log(x,.1,1.,unc="bg",meta=True,mc=1.,eta_max=.1,adapt=True,eta_a=.02)
        since=np.zeros(len(x),int);c=0
        for t in range(len(x)): c=0 if cp[t] else c+1; since[t]=c
        m=since>20; ncalm+=m.sum(); rates+=list(L[m,0]); Ds+=list(L[m,1]); ratio+=list(L[m,2]/sg[m]); taus+=list(L[m,3]); afs+=list(L[m,4]); fa+=(L[m,1]>.3).sum()
        Hs.append(L[-1,5]); Htrue.append(cp.mean())
    print(f"{NAMES[wi]:9s} calm rate med {np.median(rates):.3f} mean {np.mean(rates):.3f} | D mean {np.mean(Ds):.3f} FA(D>.3)/100calm {100*fa/ncalm:.2f} | tau {np.mean(taus):.3f} floor {np.mean(afs):.3f} | noise est/true {np.median(ratio):.2f} | H end {np.mean(Hs):.3f} true {np.mean(Htrue):.3f}")
