"""For the figure: every size of every net (not only the one picked on tuning folds), real and shuffled data, test folds, seed 0. Exploratory. Also the effect of the joining threshold on count models."""
import pickle,itertools
from lib import *
j,T=labelled(); K=len(T); f=folds(j); rec=j.recording.to_numpy(); y0=j.y.to_numpy(); n=np.concatenate([np.arange(len(q)) for q in seqs(y0,rec)]); R=[]
CF=[('LSTM',dict(d=8,drop=.1)),('LSTM',dict(d=16,drop=.1)),('LSTM',dict(d=32,drop=.2)),('LSTM',dict(d=64,drop=.3)),('LSTM',dict(d=128,drop=.4)),('LSTM',dict(d=256,drop=.5)),('Transformer',dict(d=16,L=1,drop=.1)),('Transformer',dict(d=32,L=1,drop=.1)),('Transformer',dict(d=32,L=2,drop=.3)),('Transformer',dict(d=64,L=2,drop=.2)),('Transformer',dict(d=128,L=3,drop=.3)),('Transformer',dict(d=256,L=6,h=8,drop=.3))]+[('HMM',N) for N in (2,4,8,12,16,24,48)]
for D in ['real','shuffled']:
    y=y0 if D=='real' else shuffle_within(y0,rec,101)
    for kind,c in CF:
        b=np.zeros(len(y)); np_=0
        for k in range(NF):
            te=f==k; va=f==(k+1)%NF; Q=[seqs(y[m],rec[m]) for m in (~te&~va,va,te)]
            if kind=='HMM': P=HMM(c,K,seed=0).fit(Q[0]).pred(Q[2]); np_=c*(c-1)+c*(K-1)+c-1
            else: W=[Windows(q,K,64) for q in Q]; torch.manual_seed(0); net=(LSTM if kind=='LSTM' else TF)(K,ctx=64,**c); np_=sum(p.numel() for p in net.parameters()); train(net,W[0],W[1],epochs=40,seed=0); P=predict(net,W[2])
            b[te]=bits(P,y[te])
        r=boot(b[n>0],rec[n>0]); R.append(dict(data=D,kind=kind,cfg=str(c),params=np_,bits=r[0],lo=r[1],hi=r[2])); print(R[-1],flush=True); pd.DataFrame(R).to_csv(OUT+'/a_size.csv',index=False)
print('joining threshold')
for th in [-99,.25,1.,2.]:
    j,T=labelled(th) if th>-99 else labelled(-1e9); f=folds(j); rec=j.recording.to_numpy(); y=j.y.to_numpy(); n=np.concatenate([np.arange(len(q)) for q in seqs(y,rec)]); B={}
    for k in range(NF):
        te=f==k; va=f==(k+1)%NF; Q=[seqs(y[m],rec[m]) for m in (~te&~va,va,te)]; ok=n[va]>0; sc=lambda P:bits(P,y[va])[ok].mean(); pu=NGram(1,K,s=5).fit(Q[0]).p(())
        z=lambda nm,P:B.setdefault(nm,np.zeros(len(y))).__setitem__(te,bits(P,y[te])); G={o:min([NGram(o,K,'mp',s).fit(Q[0]) for s in [5,20,50,100]],key=lambda g:sc(g.pred(Q[1]))) for o in (2,3)}
        a=min(itertools.product([.3,1,3],[1,2,4,8]),key=lambda a:sc(cache_pred(Q[1],pu,*a))); cv,ce=cache_pred(Q[1],pu,*a),cache_pred(Q[2],pu,*a); w=min(np.arange(0,1.01,.1),key=lambda w:sc(w*G[3].pred(Q[1])+(1-w)*cv)); z('bigram',G[2].pred(Q[2])); z('trigram',G[3].pred(Q[2])); z('trigram+cache',w*G[3].pred(Q[2])+(1-w)*ce)
    m=n>0; print('join <',th,'s: whistles',len(j),'repeat share',round((y[1:]==y[:-1])[m[1:]].mean(),3),{a:round(b[m].mean(),3) for a,b in B.items()},'trigram-bigram',np.round(boot((B['trigram']-B['bigram'])[m],rec[m]),3),'cache adds',np.round(boot((B['trigram+cache']-B['trigram'])[m],rec[m]),3),flush=True)
print('SIZE done')
