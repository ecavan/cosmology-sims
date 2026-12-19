"""Landscape-only prediction of the domains: adiabatic flooding.
Raise the level l from the bottom of the landscape. A connected piece of {g < l} with no domain yet becomes a
new domain when the operator -lap + eps(x), eps = clip(g - l, -1, 1), first has a negative lowest eigenvalue
on it (tau = inf), or, with a finite quench time tau, when the accumulated growth
G = tau * sum |lambda0| dl exceeds gstar. Sites that come below the level next to an existing domain join it."""
import numpy as np, scipy.ndimage as ndi, scipy.sparse.linalg as sla, sys, time
from common import *

def lowest_eig(g, lev, coords, dom, margin=6):
    n=N
    z,y,x=coords
    def unwrap(v):
        v0=v[0]; return (v-v0+n//2)%n-n//2+v0
    z,y,x=unwrap(z),unwrap(y),unwrap(x)
    lo=[v.min()-margin for v in (z,y,x)]; hi=[v.max()+margin+1 for v in (z,y,x)]
    ix=np.ix_(*[np.arange(a,b)%n for a,b in zip(lo,hi)])
    eps=np.clip(g[ix]-lev,-1,1)
    member=np.zeros(eps.shape,bool); member[z-lo[0],y-lo[1],x-lo[2]]=True
    d=dom[ix]
    eps=np.where(d>0, 2*np.abs(eps), eps)          # around a settled domain the curvature is +2|eps|
    eps=np.where((eps<0)&~member&(d==0), 0.0, eps)  # other unsettled pieces: neutral
    sh=eps.shape
    def mv(v):
        u=v.reshape(sh); out=(6+eps)*u
        for ax in range(3):
            s1=[slice(None)]*3; s2=[slice(None)]*3
            s1[ax]=slice(1,None); s2[ax]=slice(None,-1)
            out[tuple(s1)]-=u[tuple(s2)]; out[tuple(s2)]-=u[tuple(s1)]
        return out.ravel()
    size=eps.size
    if size<64: return 1.0
    v0=member.ravel().astype(float)+0.01
    w=sla.eigsh(sla.LinearOperator((size,size),matvec=mv,dtype=float),k=1,which='SA',tol=1e-3,v0=v0,ncv=min(24,size-1),return_eigenvectors=False)
    return float(w[0])

def flood(g, levels_out, tau=np.inf, gstar=5.0, dl=0.04, hold=1600.0, verbose=True):
    dom=np.zeros(g.shape,np.int32); ndom=0
    G={}   # accumulated growth, keyed by the flat index of the piece's deepest site
    out={}
    lev=np.floor(g.min()/dl)*dl
    outs=sorted(levels_out)
    t0=time.time(); ntest=0
    gflat=g.ravel()
    while outs:
        lev=round(lev+dl,6)
        final = abs(lev-outs[0])<1e-9
        S=g<lev
        # 1. existing domains spread into newly allowed sites
        while True:
            un=S&(dom==0)
            nb=np.zeros_like(dom)
            for ax in range(3):
                for sft in (1,-1):
                    np.maximum(nb,np.roll(dom,sft,ax),out=nb)
            grow=un&(nb>0)
            if not grow.any(): break
            dom[grow]=nb[grow]
        # 2. pieces without a domain: test
        un=S&(dom==0)
        lab,k=label_periodic(un)
        if k:
            sz=np.bincount(lab.ravel(),minlength=k+1)
            order=np.argsort(lab.ravel(),kind='stable'); starts=np.cumsum(sz)
            for i in range(1,k+1):
                if sz[i]<20: continue
                idx=order[starts[i-1]:starts[i]]
                depth=lev-gflat[idx].min()
                if sz[i] < 0.15*(4*np.pi/3)*(np.pi/(2*np.sqrt(min(depth,1.0))))**3: continue
                lam=lowest_eig(g,lev,np.unravel_index(idx,g.shape),dom); ntest+=1
                if lam>=0: continue
                key=int(idx[np.argmin(gflat[idx])])
                if np.isinf(tau): grown=True
                else:
                    G[key]=G.get(key,0.0)+tau*(-lam)*dl+(hold*(-lam) if final else 0.0)
                    grown=G[key]>=gstar
                if grown:
                    ndom+=1; dom.ravel()[idx]=ndom
        if final:
            out[outs.pop(0)]=dom.copy()
            if verbose: print(f'  level {lev}: {ndom} domains, {ntest} eigen tests, {time.time()-t0:.0f}s',flush=True)
    return out

def compare(g, dom, c, phi=None, deep=0.1):
    dm=(np.clip(g-c,-1,1)<-deep)
    inm=dm&(dom>0)
    ids,cnt=np.unique(dom[inm],return_counts=True)
    res=dict(pred_domains=int((cnt>=8).sum()), pred_boundary_links=links(inm,dom), pred_walls=links(inm,dom)/2)
    if phi is not None:
        m=measure(g,phi,c); sgn=m['sgn']; cm=m['cm']
        res['meas_walls']=m['walls_cond']
        both=cm&inm
        # how many measured walls sit on a predicted boundary, and how many predicted boundaries carry a wall
        on=0; bd=0; wl=0
        for ax in range(3):
            pair=both&np.roll(both,-1,ax)
            b=pair&(dom!=np.roll(dom,-1,ax)); w=pair&(sgn!=np.roll(sgn,-1,ax))
            on+=int((b&w).sum()); bd+=int(b.sum()); wl+=int(w.sum())
        res.update(walls_on_pred_boundary=on/max(wl,1), pred_boundary_with_wall=on/max(bd,1), cond_not_predicted=float((cm&~inm).sum()/max(cm.sum(),1)), predicted_not_cond=float((inm&~cm).sum()/max(inm.sum(),1)))
        # purity: within each predicted domain, share of sites having the domain's majority sign
        pos=np.bincount(dom[both],weights=sgn[both].astype(float)); tot=np.bincount(dom[both])
        maj=np.maximum(pos,tot-pos); res['purity']=float(maj.sum()/max(tot.sum(),1))
    return res
