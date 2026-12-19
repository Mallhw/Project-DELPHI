"""ADDED after the plan (coordinator request): renewal / repeat-length baseline for A.
p(next | current type, length of the current run capped at R), backing off to p(next | current type). Never sees earlier types."""
import pickle,sys
from lib import *
tag='_date' if 'date' in sys.argv else ''
j,T=labelled(); K=len(T); f=folds(j,'date' if tag else 'recording'); rec=j.recording.to_numpy(); y0=j.y.to_numpy(); n=np.concatenate([np.arange(len(q)) for q in seqs(y0,rec)]); R={}
def feats(y):
    r=np.ones(len(y),int)
    for i in range(1,len(y)): r[i]=r[i-1]+1 if n[i]>0 and y[i]==y[i-1] else 1
    return np.r_[0,y[:-1]],np.r_[1,r[:-1]]          # previous type, its run length so far
for D in ['real']+([] if tag else ['shuf0','shuf1']):
    y=y0 if D=='real' else shuffle_within(y0,rec,101+int(D[4:])); pr,rl=feats(y)
    for mode in ['renewal','renewal-full']:          # 'renewal': run length changes only the chance of stopping; '-full': may also change which type follows
        P=np.full((len(y),K),np.nan)
        for k in range(NF):
            te=f==k; va=f==(k+1)%NF; tr=~te&~va; pu=NGram(1,K,s=5).fit(seqs(y[tr],rec[tr])).p(()); it=tr&(n>0); best=None
            for Rm in [2,3,4,6,8,12]:
                c=np.zeros((K,Rm+1,K)); np.add.at(c,(pr[it],np.minimum(rl[it],Rm),y[it]),1)
                for s1 in [2,5,20]:
                    b=c.sum(1); b=(b+s1*pu)/(b.sum(1,keepdims=True)+s1)
                    for s2 in [2,5,10,20,50,100]:
                        if mode=='renewal-full': q=(c+s2*b[:,None])/(c.sum(2,keepdims=True)+s2)
                        else:
                            I=np.arange(K); st=b[I,I]; h=(c[I,:,I]+s2*st[:,None])/(c.sum(2)+s2); o=b.copy(); o[I,I]=0; o/=o.sum(1,keepdims=True); q=o[:,None]*(1-h[...,None]); q[I,:,I]=h
                        p=q[pr,np.minimum(rl,Rm)]; p[n==0]=pu; v=bits(p[va],y[va])[n[va]>0].mean()
                        if best is None or v<best[0]: best=(v,p[te],(Rm,s1,s2))
            P[te]=best[1]; print(D,mode,k,best[0].round(4),best[2])
        R[(D,mode)]=P; m=n>0; print(D,mode,'TEST bits',bits(P,y)[m].mean().round(4))
pickle.dump(R,open(f'{OUT}/a_renewal{tag}.pkl','wb'))
