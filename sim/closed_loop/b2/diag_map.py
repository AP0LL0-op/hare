import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent19 import run_bank2
from b2.calib1 import SES
def mapdiag(lif):
    E=[];L=[]
    for x in SES:
        lg=[]; run_bank2(x,lif=lif,log=lg); E+= [d['exact'] for d in lg]; L+=[d['lif'] for d in lg]
    E=np.array(E); L=np.array(L); f=E[:,-1]; g=L[:,-1]
    bins=[0,.01,.03,.1,.3,.6,.9,1.01]
    print("fresh share: exact bin -> mean lif (n)")
    for a,b in zip(bins[:-1],bins[1:]):
        mk=(f>=a)&(f<b); print(f"  [{a:.2f},{b:.2f}) {g[mk].mean():.3f} (n={mk.sum()})")
    # top unit share
    top=E[:,:-1].max(1); idx=E[:,:-1].argmax(1); lt=L[np.arange(len(L)),idx]
    print("top-unit share exact bin -> lif")
    for a,b in zip([0,.3,.6,.9,.99],[.3,.6,.9,.99,1.01]):
        mk=(top>=a)&(top<b); print(f"  [{a:.2f},{b:.2f}) {lt[mk].mean():.3f} (n={mk.sum()})")
for cfg in [dict(G=.5,sigma=.35,I0=2.,J_IE=30.,J_EI=16.,ne=50,Tw=200.), dict(G=.8,sigma=.5,I0=1.3,J_IE=10.,J_EI=4.,ne=50,Tw=100.)]:
    print(cfg); mapdiag(cfg)
