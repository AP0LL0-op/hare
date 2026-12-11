import sys, math, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from dev_bench import DEV, calm
from sim1 import R, U, ETA, tpdf
from agent8 import run_hare_r
from agent3 import run_bocpd
names = ["cp10/.05","cp10/.15","cp25/.05","cp25/.15","nswitch","mixed","regime","N1drift","N2","N3t","N4","N5","F1s5","F2","F3s40","F4","F5sw","G1s20","G2s60","G3sw","G4reg","G5","H1sw","H2ramp","H3s25","H4reg","H5s50"]
rows = []
for j, S in enumerate(DEV):
    h = np.nanmean([calm(run_hare_r(s[0], .1, 1., hazard="D"), s[1], s[2]) for s in S]); b = np.nanmean([calm(run_bocpd(s[0], h=.02, b0=225.), s[1], s[2]) for s in S])
    rows.append((names[j], h, b))
rows = [r for r in rows if not np.isnan(r[1])]
for n, h, b in sorted(rows, key=lambda r: r[1] - r[2], reverse=True)[:8]: print(f"{n:9s} calm HARE {h:6.2f}  BOCPD {b:6.2f}  gap {h-b:+.2f}")
def trace(x, a=.1, k=1., s0=R/20.):
    n=len(x); B=R/2.; A,Bn=s0*s0,1.; rs=0.; cq=[0.,0.]; prev=None; tau=.5; out=[]
    for t in range(n):
        S=A/Bn; s2=S*(Bn+1)/Bn; nu=max(Bn,1e-3); s2w=S*(2-.3)/2; sh=math.sqrt(s2w); d=x[t]-B
        if prev is not None:
            r_p,ord_p,x_p,sh_p=prev; g=(abs(x[t]-ord_p)-abs(x[t]-x_p))/sh_p
            cq[0]*=(1-ETA); cq[1]*=(1-ETA); cq[0]+=r_p*max(g,0.); cq[1]+=r_p*abs(g)
        q=(cq[0]+1)/(cq[1]+2); H=(rs+1)/(t+2); r=H*U/(H*U+(1-H)*tpdf(d,s2*k*k,nu)); D=q*r
        prev=(r,B+max(tau,a)*d,x[t],sh); al=D+(1-D)*max(tau,a); out.append((sh,tau,D,al,r,H,q))
        B=min(max(B+al*d,0.),R); Uv=D*s2w+(1-D)*tau*s2w+D*(1-D)*(d*(1-tau))**2; tau=Uv/(Uv+s2w)
        A*=(1-ETA); Bn*=(1-ETA); A+=(1-r)*d*d; Bn+=(1-r); rs+=D
    return np.array(out)
for j, nm, sg in [(14, "F3s40", 40.), (24, "H3s25", 25.)]:
    acc = []
    for s in DEV[j]:
        tr = trace(s[0]); since = np.zeros(400, int); c = 0
        for t in range(400): c = 0 if s[2][t] else c + 1; since[t] = c
        acc.append(tr[since > 20])
    a = np.concatenate(acc)
    print(f"{nm}: calm trials: noise {a[:,0].mean():.1f} (true {sg}); tau {a[:,1].mean():.3f}; D {a[:,2].mean():.3f}; rate {a[:,3].mean():.3f}; r {a[:,4].mean():.3f}; H {a[:,5].mean():.3f}; q {a[:,6].mean():.2f}")
