"""Does pretraining on the unlabelled audio help predict shape tokens in the labelled recordings?"""
import pickle,time
from lib import *
import lib
J=pd.read_parquet(OUT+'/lab_units.parquet'); j,T=labelled(); f0=folds(j); assert (J.recording.to_numpy()==j.recording.to_numpy()).all(); J['fold']=f0; J=J[J.has].sort_values(['recording','start']).reset_index(drop=True)
K=64; y=J.tok64.to_numpy(); f=J.fold.to_numpy(); rec=J.recording.to_numpy(); sil=(J.ta-J.groupby('recording').tb.shift()).fillna(1e9).to_numpy(); bout=np.cumsum(sil>3.2)
D=pd.read_parquet(OUT+'/units.parquet'); R={'meta':J}; t0=time.time()
def unl(m): q=D[m]; return seqs(q.tok64.to_numpy(),q.segment.to_numpy())
gU={nm:NGram(3,K,'mp',200).fit(unl((D.split=='train')&m)) for nm,m in [('2124',D.year>=2021),('all',D.year>0)]}
class Adapt:                                    # trigram counts from labelled data, falling back on the unlabelled trigram
    def __init__(S,G,base,s): S.G,S.b,S.s=G,base,s
    def pred(S,Q):
        out=[]
        for q in Q:
            for i in range(len(q)):
                h=tuple(([-1]+[int(v) for v in q[:i]])[-2:]); p=S.b.p(h)
                for m in range(len(h)+1):
                    c=S.G.c[m].get(h[len(h)-m:]); 
                    if c is not None: p=(c+S.s*p)/(c.sum()+S.s)
                out.append(p)
        return np.array(out)
def load(nm,s): z=torch.load(f'{OUT}/net_{nm}_s{s}.pt',weights_only=False); n=TF(z['K'],ctx=z['ctx'],**z['cfg']); n.load_state_dict(z['sd']); return n.to(DEV),z
for cut,unit in [('recording',rec),('bout',bout)]:
    n=np.concatenate([np.arange(len(q)) for q in seqs(y,unit)]); put=lambda m,te,P:R.setdefault((cut,m),np.full((len(y),K),np.nan)).__setitem__(te,P)
    for k in range(NF):
        te=f==k; va=f==(k+1)%NF; tr=~te&~va; Qt,Qv,Qe=[seqs(y[m],unit[m]) for m in (tr,va,te)]; ok=n[va]>0; yv=y[va]; sc=lambda P:bits(P,yv)[ok].mean(); note=[]
        put('unigram',te,np.repeat(NGram(1,K,s=20).fit(Qt).p(())[None],te.sum(),0))
        for o in (2,3): g=min([NGram(o,K,'mp',s).fit(Qt) for s in [10,20,50,100,200,400]],key=lambda g:sc(g.pred(Qv))); put(f'ngram{o}',te,g.pred(Qe))
        g3=NGram(3,K,'mp',1).fit(Qt)
        for nm in gU: a=min([Adapt(g3,gU[nm],s) for s in [10,20,50,100,200,400,1000]],key=lambda a:sc(a.pred(Qv))); put(f'ngram3 adapted from {nm}',te,a.pred(Qe)); put(f'ngram3 {nm} zero-shot',te,gU[nm].pred(Qe))
        Wt,Wv,We=[Windows(q,K,32) for q in (Qt,Qv,Qe)]; cf=[dict(d=32,L=1,drop=.2),dict(d=64,L=2,drop=.2),load('pre2124',0)[1]['cfg']]
        c=min(cf,key=lambda c:train(TF(K,ctx=32,**c),Wt,Wv,epochs=40,seed=0,lr=1e-3)[0]); note.append(c)
        for s in range(3):
            net=TF(K,ctx=32,**c); train(net,Wt,Wv,epochs=40,seed=s,lr=1e-3); put(f'tf scratch_s{s}',te,predict(net,We))
            for nm,ck in [('2124','pre2124'),('all','preall')]:
                net,_=load(ck,s); put(f'tf {nm} zero-shot_s{s}',te,predict(net,We)); best=None
                for lr in (1e-4,4e-4):
                    net,_=load(ck,s); v=train(net,Wt,Wv,epochs=20,seed=s,lr=lr,pat=5)[0]
                    if best is None or v<best[0]: best=(v,predict(net,We),lr)
                put(f'tf {nm} fine-tuned_s{s}',te,best[1])
        print(cut,k,note,round(time.time()-t0),flush=True)
    R[(cut,'n')]=n; pickle.dump(R,open(OUT+'/c4_transfer.pkl','wb'))
    ms=sorted({m.split('_s')[0] for c_,m in [z for z in R if isinstance(z,tuple)] if c_==cut and m!='n'})
    for m in ms:
        b=np.mean([bits(P,y) for z,P in R.items() if isinstance(z,tuple) and z[0]==cut and z[1].split('_s')[0]==m],0); print(f'{cut:10s}{m:34s}',np.round(boot(b[n>0],rec[n>0]),3))
