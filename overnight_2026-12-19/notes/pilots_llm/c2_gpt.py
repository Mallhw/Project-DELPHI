"""Experiment C main: next-token models on the 114 h. Usage: c2_gpt.py job [job...]; results -> out/c2_<job>.pkl (per-item test bits etc.)"""
import sys,time,pickle,itertools
from lib import *
CTXS=[0,1,2,3,4,6,8,12,16,32]
CF=[dict(d=64,L=2,drop=.1),dict(d=128,L=4,drop=.1),dict(d=128,L=4,drop=.25),dict(d=256,L=6,h=8,drop=.25)]
def load(kind):
    D=pd.read_parquet(OUT+('/dets.parquet' if kind.startswith('emb') else '/units.parquet')); D=D[D.split!='drop'].reset_index(drop=True); D['y']=D[kind]; return D
def data(D,m,K,ctx,shuf=None):
    q=D[m]; y=q.y.to_numpy(); s=q.segment.to_numpy()
    if shuf is not None: y=shuffle_within(y,s,shuf)
    Q=seqs(y,s); w=Windows(Q,K,ctx); w.Q=Q; w.df=q; add_groups(w,q.grp.to_numpy(),np.unique(s,return_inverse=True)[1]); return w
def job(name,kind,K,cfgs,seeds=3,shuf=None,trainmask=None,testmask=None,controls=True,epochs=30,counts=True,ctx=32):
    fn=f'{OUT}/c2_{name}.pkl'
    if os.path.exists(fn): print(name,'exists'); return
    t0=time.time(); D=load(kind); sp=D.split.to_numpy(); tm=np.ones(len(D),bool) if trainmask is None else trainmask(D); em=np.ones(len(D),bool) if testmask is None else testmask(D)
    tr,va,te=[data(D,(sp==s)&(em if s=='test' else tm),K,ctx,shuf) for s in ('train','val','test')]; yv,ye=va.y,te.y; okv=va.n>0; sc=lambda P:bits(P,yv)[okv].mean(); prev=np.r_[0,ye[:-1]]
    R=dict(meta=te.df[['segment','block','grp','year']].assign(n=te.n,y=ye,prev=prev).reset_index(drop=True),note={}); print(name,'targets',[(w.n>0).sum() for w in (tr,va,te)],flush=True)
    def put(m,P): R[m]=dict(b=bits(P,ye).astype(np.float32),bs=bits(noprev(P,prev),ye).astype(np.float32),acc=(P.argmax(1)==ye),accs=(noprev(P,prev).argmax(1)==ye))
    if counts:
        pu=NGram(1,K,s=5).fit(tr.Q).p(()); put('unigram',np.repeat(pu[None],len(ye),0))
        gk,ge=np.unique(tr.df.grp,return_inverse=True); cg=np.stack([np.bincount(tr.y[ge==i],minlength=K)+20*pu for i in range(len(gk))]); cg/=cg.sum(1,keepdims=True); mp=dict(zip(gk,cg)); put('unigram|condition',np.stack([mp.get(g,pu) for g in te.df.grp]))
        r=min(np.arange(0,.9,.05),key=lambda r:sc(repeat_pred(va.Q,pu,r))); put('repeat-last',repeat_pred(te.Q,pu,r)); R['note']['r']=r
        a,h=min(itertools.product([.5,1,2,4,8,16],[1,2,4,8,1e6]),key=lambda a:sc(cache_pred(va.Q,pu,*a))); cv,ce=cache_pred(va.Q,pu,a,h),cache_pred(te.Q,pu,a,h); put('cache',ce); R['note']['cache']=(a,h); best=None
        for o in range(2,7):
            g=min([NGram(o,K,kd,s).fit(tr.Q) for kd,s in [('mp',s) for s in [5,10,20,50,100,200]]+[('kn',.75),('kn',.9)]],key=lambda g:sc(g.pred(va.Q))); pv=g.pred(va.Q); put(f'ngram{o}',g.pred(te.Q)); R['note'][f'ngram{o}']=(g.kind,g.s,sc(pv))
            if best is None or sc(pv)<best[0]: best=(sc(pv),g,o)
        g=best[1]; w=min(np.arange(0,1.01,.1),key=lambda w:sc(w*g.pred(va.Q)+(1-w)*cv)); put('ngram+cache',w*g.pred(te.Q)+(1-w)*ce); R['note']['mix']=(best[2],w); print(name,R['note'],round(time.time()-t0),'s',flush=True)
    vs=[]
    for c in cfgs:
        if len(cfgs)==1: break
        net=TF(K,ctx=ctx,**c); v=train(net,tr,va,epochs=epochs,bs=512,seed=0,pat=4,bucket=True,lr=1e-3); vs.append(v[0]); print(name,c,v,round(time.time()-t0),'s',flush=True)
    c=cfgs[int(np.argmin(vs))] if vs else cfgs[0]; R['note']['cfg']=(c,vs); PE=[]
    for s in range(seeds):
        net=TF(K,ctx=ctx,**c); v=train(net,tr,va,epochs=epochs,bs=512,seed=10+s,pat=4,bucket=True,lr=1e-3); P=predict(net,te); put(f'tf_s{s}',P); PE.append(P); print(name,'seed',s,v,bits(P,ye)[te.n>0].mean(),round(time.time()-t0),'s',flush=True)
        for k in CTXS:
            if k<=ctx: put(f'tf_s{s}_k{k}',predict(net,te,k))
        torch.save(dict(cfg=c,K=K,ctx=ctx,sd={a:b.cpu() for a,b in net.state_dict().items()}),f'{OUT}/net_{name}_s{s}.pt')
    put('tf_ens',np.mean(PE,0))
    if controls:
        for nm,kw in [('bag-butlast',dict(bag='butlast')),('bag-all',dict(bag='all')),('swap',dict(swap=True))]:
            for s in range(min(seeds,2)):
                net=TF(K,ctx=ctx,**c); v=train(net,tr,va,epochs=epochs,bs=512,seed=10+s,pat=4,bucket=True,lr=1e-3,**kw)
                for z in range(3): put(f'{nm}_s{s}_z{z}',predict(net,te,seed=z,**kw))
                print(name,nm,s,v,R[f'{nm}_s{s}_z0']['b'][te.n>0].mean(),round(time.time()-t0),'s',flush=True)
    pickle.dump(R,open(fn+'.tmp','wb')); os.replace(fn+'.tmp',fn); print(name,'done',round(time.time()-t0),'s',flush=True)
def cfg():  # config chosen on the tuning blocks of the main job
    return [pickle.load(open(OUT+'/c2_main64.pkl','rb'))['note']['cfg'][0]]
J=dict(main64=lambda:job('main64','tok64',64,CF),
 shuf64=lambda:job('shuf64','tok64',64,cfg(),seeds=2,shuf=5,controls=False),
 k16=lambda:job('k16','tok16',16,cfg(),seeds=2), k256=lambda:job('k256','tok256',256,cfg(),seeds=2),
 embn=lambda:job('embn','emb_nuis',64,cfg(),seeds=2), embr=lambda:job('embr','emb_raw',64,cfg(),seeds=1,controls=False),
 **{f'loyo{Y}':(lambda Y=Y:job(f'loyo{Y}','tok64',64,cfg(),seeds=2,controls=False,trainmask=lambda D:(D.year!=Y).to_numpy(),testmask=lambda D:(D.year==Y).to_numpy())) for Y in (2021,2023,2024)},
 pre2124=lambda:job('pre2124','tok64',64,cfg(),seeds=3,controls=False,counts=False,trainmask=lambda D:(D.year>=2021).to_numpy()),
 preall=lambda:job('preall','tok64',64,cfg(),seeds=3,controls=False,counts=False))
if __name__=='__main__':
    for n in sys.argv[1:]: J[n]()
