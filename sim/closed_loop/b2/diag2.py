import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent19 import run_bank2
from b2.calib1 import SES
cfg=dict(ne=50, sigma=.35, I0_i=0., G=.5, I0=3.5, J_IE=60., J_EI=128., Tw=200.)
E=[];L=[];T=[]
for x in SES:
    lg=[]; run_bank2(x,lif=cfg,log=lg); E+=[d['exact'] for d in lg]; L+=[d['lif'] for d in lg]
E=np.array(E);L=np.array(L); f=E[:,-1]; g=L[:,-1]
print("mean fresh exact %.4f lif %.4f"%(f.mean(),g.mean()))
for a,b in zip([0,.001,.01,.03,.1,.3,.6,.9],[.001,.01,.03,.1,.3,.6,.9,1.01]):
    mk=(f>=a)&(f<b); print(f" fresh [{a},{b}) lif {g[mk].mean():.4f} exact {f[mk].mean():.4f} n={mk.sum()}")
# second-best unit share (ambiguity) 
srt=np.sort(E[:,:-1],1); idx=np.argsort(E[:,:-1],1)
sec=srt[:,-2]; ls=L[np.arange(len(L)),idx[:,-2]]
for a,b in zip([0,.001,.01,.05,.2],[.001,.01,.05,.2,.6]):
    mk=(sec>=a)&(sec<b); print(f" 2nd unit [{a},{b}) lif {ls[mk].mean():.4f} exact {sec[mk].mean():.4f} n={mk.sum()}")
