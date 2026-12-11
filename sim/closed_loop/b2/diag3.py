import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent19 import run_bank2
from dev_bench import DEV
cfg=dict(J_EI=128., Tw=200., ne=50, I0_i=0., G=.35, sigma=.6, I0=5., J_IE=150.)
for wi in (21,3):
  E=[];L=[]
  for x in [DEV[wi][i][0] for i in range(4)]:
    lg=[]; run_bank2(x,lif=cfg,log=lg); E+=[d['exact'] for d in lg]; L+=[d['lif'] for d in lg]
  E=np.array(E);L=np.array(L); f=E[:,-1]; g=L[:,-1]; print("world",wi,"mean fresh exact %.3f lif %.3f"%(f.mean(),g.mean()))
  for a,b in zip([0,.01,.03,.1,.3,.6,.9],[.01,.03,.1,.3,.6,.9,1.01]):
    mk=(f>=a)&(f<b); print(f"  [{a},{b}) lif {g[mk].mean():.3f} exact {f[mk].mean():.3f} n={mk.sum()}")
  top=E[:,:-1].max(1); i=E[:,:-1].argmax(1); lt=L[np.arange(len(L)),i]
  for a,b in zip([0,.3,.6,.9],[.3,.6,.9,1.01]):
    mk=(top>=a)&(top<b); print(f"  top[{a},{b}) lif {lt[mk].mean():.3f} exact {top[mk].mean():.3f} n={mk.sum()}")
