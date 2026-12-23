"""Round 10: E, E_H, q recomputed from the committed spectra, and the fraction of E_nl = R/L - 1 reproduced by the history runs
(ratio of means, paired delta-method SE). L from ez_checks.txt (a). Arithmetic, not registered.  python r10_enl_fraction.py"""
import numpy as np, sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent/"out"; Z=("2.0000","1.0000","0.5000","0.0000")
L={'B1':(1.26338,1.15471,1.08827,1.),'B2':(1.39039,1.23114,1.12935,1.)}
def band(a,b):
    k,P,n=a[:3]; s=(k>.5)&(k<=1); return float(np.sum(n[s]*P[s]/b[1][s])/np.sum(n[s]))
def load(d,j,z): return np.load(O/d/j/'result.npz')[f'pk_{z}']
se=lambda v:v.std(ddof=1)/np.sqrt(len(v))
hn={'B1':'histv2_','B2':'histB2v2_'}; bd={'B1':'round5/item3','B2':'round7/ref'}
names=sorted(p.name for p in (O/'round10/hist').iterdir()); print(len(names),names[:1],names[-1:])
for v in ('B1','B2'):
    H=[n for n in names if n.startswith(hn[v])]
    for i,z in enumerate(Z):
        eh=[];eb=[]
        for h in H:
            t=h.split('_')[-1]; A=load('round5/item3',f'A_nu+0.05_s8_{t}',z); B=load(bd[v],f'{v}_nu+0.05_s8_{t}',z)
            eh.append(band(load('round10/hist',h,z),A)-1); eb.append(band(B,A)-1)
        eh,eb=map(np.array,(eh,eb)); q=eh/eb; l=L[v][i]; nh,nb=(1+eh)/l-1,(1+eb)/l-1
        F=eh.mean()/eb.mean(); Fn=nh.mean()/nb.mean(); u=(nh-Fn*nb)/nb.mean(); w=(eh-F*eb)/eb.mean()
        print(f"{v} z={z[:3]} n={len(q)} E_B {eb.mean():+.4f}±{se(eb):.4f} E_H {eh.mean():+.4f}±{se(eh):.4f} q {q.mean():.3f}±{se(q):.3f} ratio of means {F:.4f}±{se(w):.4f} | linear-divided: E_nl,B {nb.mean():+.4f} E_nl,H {nh.mean():+.4f} F_nl {Fn:.3f}±{se(u):.3f}")
