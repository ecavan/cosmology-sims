from flood import *
import pickle, os
def pair_stats(g, dom, c, phi, r=3):
    rw=real_walls(g,phi,c); sgn=rw['sgn']; strong=rw['strong']
    dm=(np.clip(g-c,-1,1)<-0.1); inm=dm&(dom>0)
    nd=dom.max()+1
    w=(strong&inm)
    pos=np.bincount(dom[w],weights=sgn[w].astype(float),minlength=nd); tot=np.bincount(dom[w],minlength=nd)
    settled=tot>=8
    maj=np.where(pos*2>=tot,1,-1); purity=np.maximum(pos,tot-pos)/np.maximum(tot,1)
    # adjacency
    pl={}
    bmask=np.zeros(g.shape,bool)
    for ax in range(3):
        d2=np.roll(dom,-1,ax); pair=inm&np.roll(inm,-1,ax)&(dom!=d2)
        bmask|=pair; bmask|=np.roll(pair,1,ax)
        a=dom[pair]; b=d2[pair]
        lo=np.minimum(a,b); hi=np.maximum(a,b)
        u,cn=np.unique(lo.astype(np.int64)*nd+hi,return_counts=True)
        for k,v in zip(u,cn): pl[k]=pl.get(k,0)+int(v)
    keys=np.array(list(pl)); cnt=np.array([pl[k] for k in keys]); A=keys//nd; B=keys%nd
    ok=settled[A]&settled[B]; opp=maj[A]!=maj[B]
    near=dilate_periodic(bmask,r)
    # measured wall links near / far from a predicted boundary
    nearw=0; allw=0
    for ax in range(3):
        wl=rw['mask']&np.roll(rw['mask'],-1,ax)&(sgn!=np.roll(sgn,-1,ax))
        allw+=int(wl.sum()); nearw+=int((wl&near).sum())
    return dict(pred_domains=int((np.bincount(dom[inm],minlength=nd)[1:]>=8).sum()), settled_domains=int(settled[1:].sum()),
                mean_purity=float((purity*tot)[1:].sum()/tot[1:].sum()), impure_domains=int(((purity<0.9)&settled)[1:].sum()),
                adjacent_pairs=int(ok.sum()), pairs_opposite=float(opp[ok].mean()) if ok.any() else None,
                links_between_opposite=int(cnt[ok&opp].sum()), links_all_pairs=int(cnt[ok].sum()),
                meas_walls=allw, meas_walls_near_pred_boundary=nearw/max(allw,1))
if __name__=='__main__':
    for r in (0,):
        g=load_g(r)
        fn=f'dom_r{r}.pkl'
        if os.path.exists(fn): out=pickle.load(open(fn,'rb'))
        else:
            out=flood(g,[-2.0,-1.5,-1.0,-0.5],dl=0.05); pickle.dump(out,open(fn,'wb'))
        for c,cs,sub,tqs in [(-2.0,'-2','fields_isolated',[1024]),(-1.5,'-1.5','fields',[16,256,1024]),(-1.0,'-1','fields',[16,256,1024]),(-0.5,'-0.5','fields',[16,256,1024])]:
            for tq in tqs:
                print(r,c,tq,pair_stats(g,out[c],c,load_phi(r,cs,tq,sub=sub)),flush=True)
