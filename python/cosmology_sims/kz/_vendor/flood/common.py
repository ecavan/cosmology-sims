import numpy as np, scipy.ndimage as ndi
import os
# folder holding fields/ and fields_isolated/ from the 29 Nov batch; override with KZ_RUNS
F=os.environ.get('KZ_RUNS', os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','runs','3d2'))
N=192
def load_g(r): return np.fromfile(f'{F}/fields/g_n192_ell8_r{r}.f32',dtype='<f4').reshape(N,N,N).astype(np.float64)  # [z,y,x]
def load_phi(r,c,tq,h=1600,sub='fields'):
    return np.fromfile(f'{F}/{sub}/phi_n192_ell8_r{r}_c{c}_tq{tq}_h{h}.i8',dtype=np.int8).reshape(N,N,N).astype(np.float64)/100
def label_periodic(mask):
    lab,nl=ndi.label(mask)
    parent=np.arange(nl+1)
    def find(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for ax in range(3):
        a=np.take(lab,0,axis=ax).ravel(); b=np.take(lab,-1,axis=ax).ravel()
        m=(a>0)&(b>0)
        for u,v in np.unique(np.stack([a[m],b[m]],1),axis=0):
            ru,rv=find(u),find(v)
            if ru!=rv: parent[rv]=ru
    root=np.array([find(i) for i in range(nl+1)])
    uniq,inv=np.unique(root,return_inverse=True)
    return inv[lab], len(uniq)-1   # labels 0..k, 0 background
def links(mask, a):
    """count links (each once) with both ends in mask and a differing"""
    t=0
    for ax in range(3):
        t+=int(((mask&np.roll(mask,-1,ax))&(a!=np.roll(a,-1,ax))).sum())
    return t
def measure(g,phi,c,deep=0.1):
    eps=np.clip(g-c,-1,1); dm=eps<-deep
    lab,k=label_periodic(dm)
    s2=ndi.sum(phi*phi,lab,np.arange(1,k+1)); se=ndi.sum(-eps,lab,np.arange(1,k+1)); sz=ndi.sum(dm,lab,np.arange(1,k+1))
    cond=np.concatenate([[False],s2>0.25*se])
    cm=cond[lab]
    sgn=phi>=0
    return dict(pieces=int((sz>=8).sum()),pieces_cond=int(((sz>=8)&cond[1:]).sum()),walls=links(dm,sgn),walls_cond=links(cm,sgn),cm=cm,dm=dm,sgn=sgn)

def ball(r):
    a=np.arange(-r,r+1); z,y,x=np.meshgrid(a,a,a,indexing='ij'); return (z*z+y*y+x*x)<=r*r
def dilate_periodic(m,r):
    p=np.pad(m,r,mode='wrap'); return ndi.binary_dilation(p,structure=ball(r))[r:-r,r:-r,r:-r]
def real_walls(g,phi,c,deep=0.1,r=3,frac=0.5):
    """sign-change links that separate two settled regions: both ends within r sites of a site with
    phi > frac*sqrt(-eps) and of a site with phi < -frac*sqrt(-eps)."""
    eps=np.clip(g-c,-1,1); dm=eps<-deep
    amp=np.sqrt(np.maximum(-eps,0))
    sp=dm&(phi>frac*amp); sm=dm&(phi<-frac*amp)
    mask=dilate_periodic(sp,r)&dilate_periodic(sm,r)&dm
    sgn=phi>=0
    labp,kp=label_periodic(sp); labm,km=label_periodic(sm)
    szp=np.bincount(labp.ravel())[1:]; szm=np.bincount(labm.ravel())[1:]
    return dict(walls=links(mask,sgn), domains=int((szp>=8).sum()+(szm>=8).sum()), settled_frac=float((sp|sm).sum()/dm.sum()), mask=mask, sgn=sgn, strong=sp|sm)
