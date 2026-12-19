"""Experiment A. Usage: a_types.py [recording|date]"""
import sys,json,time,itertools,pickle
from lib import *
by=sys.argv[1] if len(sys.argv)>1 else 'recording'; tag='' if by=='recording' else '_date'
j,T=labelled(); K=len(T); f=folds(j,by); rec=j.recording.to_numpy(); y0=j.y.to_numpy(); lg=np.log10(np.clip(j.gap.fillna(0),0,None)+.1).to_numpy(); n_all=np.concatenate([np.arange(len(q)) for q in seqs(y0,rec)])
CK=f'{OUT}/a_pred{tag}.pkl'; R=pickle.load(open(CK,'rb')) if os.path.exists(CK) else {}   # (data,model)->P for all items (test-fold predictions); (data,model,'val') -> per-fold tuning notes
CTX=[0,1,2,3,5,10,20,64]
def put(d,m,te,P):
    R.setdefault((d,m),np.full((len(y0),K),np.nan))[te]=P
NETS={'tf':[dict(d=32,L=1,drop=.1),dict(d=32,L=2,drop=.3),dict(d=64,L=2,drop=.2),dict(d=128,L=3,drop=.3)],'lstm':[dict(d=32,drop=.2),dict(d=64,drop=.3),dict(d=128,drop=.4)]}
mk=lambda k,c,**e:(TF if k=='tf' else LSTM)(K,ctx=64,**c,**e)
datas=['real','shuf0','shuf1'] if not tag else ['real']
for D in datas:
    y=y0 if D=='real' else shuffle_within(y0,rec,101+int(D[4:]))     # shuf0 = same shuffle as used for the LLM
    for k in range(NF):
        if (D,'done',k) in R: continue
        t0=time.time(); te=f==k; va=f==(k+1)%NF; tr=~te&~va; Q=lambda m:seqs(y[m],rec[m]); Qt,Qv,Qe=Q(tr),Q(va),Q(te); ok=n_all[va]>0; yv=y[va]; sc=lambda P:bits(P,yv)[ok].mean(); note={}
        pu=NGram(1,K,s=5).fit(Qt).p(()); put(D,'unigram',te,np.repeat(pu[None],te.sum(),0))
        r=min(np.arange(0,.9,.05),key=lambda r:sc(repeat_pred(Qv,pu,r))); put(D,'repeat-last',te,repeat_pred(Qe,pu,r)); note['r']=r
        a,h=min(itertools.product([.3,1,3,10],[1,2,4,8,16,1e6]),key=lambda a:sc(cache_pred(Qv,pu,*a))); put(D,'cache',te,cache_pred(Qe,pu,a,h)); note['cache']=(a,h); cv=cache_pred(Qv,pu,a,h); ce=cache_pred(Qe,pu,a,h)
        best=None
        for o in range(2,8):
            G=[NGram(o,K,kd,s).fit(Qt) for kd,s in [('mp',s) for s in [2,5,10,20,50,100]]+[('kn',s) for s in [.5,.75,.9]]]
            g=min(G,key=lambda g:sc(g.pred(Qv))); put(D,f'ngram{o}',te,g.pred(Qe)); note[f'ngram{o}']=(g.kind,g.s,sc(g.pred(Qv)))
            if best is None or note[f'ngram{o}'][2]<best[0]: best=(note[f'ngram{o}'][2],g,o)
        g=best[1]; w=min(np.arange(0,1.01,.1),key=lambda w:sc(w*g.pred(Qv)+(1-w)*cv)); put(D,'ngram+cache',te,w*g.pred(Qe)+(1-w)*ce); note['mix']=(best[2],w); ngv=w*g.pred(Qv)+(1-w)*cv; nge=w*g.pred(Qe)+(1-w)*ce
        H_=[HMM(N,K,seed=s).fit(Qt) for N in [4,8,12,16,24] for s in range(3)]; h=min(H_,key=lambda h:sc(h.pred(Qv))); put(D,'hmm',te,h.pred(Qe)); note['hmm']=(h.N,h.seed)
        Wt,Wv,We=[Windows(q,K,64) for q in (Qt,Qv,Qe)]
        for kind in ['tf','lstm']:
            c=min(NETS[kind],key=lambda c:train(mk(kind,c),Wt,Wv,epochs=40,seed=0)[0]) if kind=='tf' or D!='shuf1' else NETS['lstm'][1]; note[kind]=c; PV=[];PE=[]
            for s in range(3 if D!='shuf1' else 1):
                net=mk(kind,c); train(net,Wt,Wv,epochs=40,seed=s)
                put(D,f'{kind}_s{s}',te,predict(net,We)); PV.append(predict(net,Wv)); PE.append(predict(net,We))
                if D!='shuf1':
                    for cx in CTX: put(D,f'{kind}_s{s}_k{cx}',te,predict(net,We,cx))
            pe,pv=np.mean(PE,0),np.mean(PV,0); put(D,f'{kind}_ens',te,pe)
            w=min(np.arange(0,1.01,.1),key=lambda w:sc(w*pv+(1-w)*ngv)); put(D,f'{kind}+ngram+cache',te,w*pe+(1-w)*nge); note[kind+'_mix']=w
        if D=='real':
            c=note['tf']
            for bag in ['butlast','all']:
                for s in range(3):
                    net=mk('tf',c); train(net,Wt,Wv,epochs=40,seed=s,bag=bag)
                    for z in range(4): put(D,f'tf_bag-{bag}_s{s}_z{z}',te,predict(net,We,bag=bag,seed=z))
            # time-aware: silence before each context whistle AND before the target (known at prediction time)
            def wx(m):
                # item i carries [its own preceding gap, gap to the NEXT item] -> last context item carries the gap before the target
                g_=lg[m]; n_=n_all[m]; nxt=np.r_[g_[1:],0]; nxt[np.r_[n_[1:]==0,True]]=0; return Windows(Q(m),K,64,np.c_[g_*(n_>0),nxt,np.ones(len(g_))])
            A,B,C=wx(tr),wx(va),wx(te)
            for s in range(3):
                net=mk('tf',c,nextra=3); train(net,A,B,epochs=40,seed=s); put(D,f'tf+time_s{s}',te,predict(net,C))
            # gap-binned bigram: p(type | previous type, gap bin)
            ed=np.log10(np.array([.0,.5,2,10])+.1); gb=np.digitize(lg,ed); pr=np.r_[0,y[:-1]]; g2=NGram(2,K,s=20).fit(Qt); P=np.zeros((te.sum(),K)); ix=np.flatnonzero(te); cnt=np.zeros((K,5,K)); it=np.flatnonzero(tr&(n_all>0)); np.add.at(cnt,(pr[it],gb[it],y[it]),1)
            for a_,i in enumerate(ix):
                if n_all[i]==0: P[a_]=pu; continue
                b=g2.p((int(pr[i]),)); c_=cnt[pr[i],gb[i]]; P[a_]=(c_+20*b)/(c_.sum()+20)
            put(D,'bigram+gap',te,P)
        R[(D,'done',k)]=note; pickle.dump(R,open(CK+'.tmp','wb')); os.replace(CK+'.tmp',CK); print(D,k,round(time.time()-t0),'s',note,flush=True)
print('finished')
