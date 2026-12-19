import sys; sys.path.insert(0,sys.argv[1]); D=sys.argv[1]
import os; os.environ['NUMBA_NUM_THREADS']='1'
from worlds import *; import multiprocessing as mp, networkx as nx, pickle
from sklearn.metrics import adjusted_mutual_info_score as ami
KS=90
def setup(join):
    d=load(join); st=d.st.to_numpy().astype(np.int64); t=d.t.to_numpy().astype(np.int64); S=Data(d)
    S.G['variant']=S.rec*10+t; S.I['variant']=grp(S.G['variant']); T=np.zeros(KS,int); T[st]=t
    return d,st,t,S,T
def pairs_public(S):      # the public code's pairing rule: next onset < 5.94 s; if it overlaps, take the one after (if also in window)
    I=[];J=[]
    for a,z in zip(S.rb[:-1],S.rb[1:]):
        for i in range(a,z-1):
            c=[j for j in range(i+1,min(z,i+3)) if S.s[j]>S.s[i] and S.s[j]-S.s[i]<WIN]
            if not c: continue
            if S.s[i+1]-S.e[i]<0:
                if len(c)>1: I.append(i);J.append(c[1])
            else: I.append(i);J.append(c[0])
    return np.array(I),np.array(J)
@njit
def pub(t,I,J,idx,b,k,n,sd):  # row probabilities, share of shuffles strictly above observed (ties not counted)
    np.random.seed(sd); C=np.zeros((k,k))
    for x in range(len(I)): C[t[I[x]],t[J[x]]]+=1
    def_=np.zeros((k,k)); P=np.zeros((k,k)); 
    for a in range(k):
        s=C[a].sum()
        if s>0: P[a]=C[a]/s
    ge=np.zeros((k,k)); u=t.copy(); Q=np.zeros((k,k))
    for p in range(n):
        shuf(u,idx,b); Q[:]=0
        for x in range(len(I)): Q[u[I[x]],u[J[x]]]+=1
        for a in range(k):
            s=Q[a].sum()
            for c in range(k):
                q=Q[a,c]/s if s>0 else 0.
                if q>P[a,c]: def_[a,c]+=1
                if q>=P[a,c]: ge[a,c]+=1
    return C,P,def_/n,(1+ge)/(1+n)
def netsum(A,W,T):        # A = edges (no self loops), W weights
    n=int((A.any(0)|A.any(1)).sum()); m=int(A.sum())
    if m==0: return dict(edges=0)
    G=nx.Graph(); M=A*W; M=M+M.T
    for a,b in zip(*np.where(np.triu(M)>0)): G.add_edge(int(a),int(b),weight=float(M[a,b]))
    c=nx.community.louvain_communities(G,weight='weight',resolution=.7,seed=0); lab={v:i for i,x in enumerate(c) for v in x}; N=list(G)
    a,b=np.where(A)
    return dict(edges=m,nodes=n,same_type=float((T[a]==T[b]).mean()),cross_edges=int((T[a]!=T[b]).sum()),modularity=nx.community.modularity(G,c,weight='weight'),communities=len(c),
        clustering=nx.transitivity(G),reciprocity=float((A&A.T).sum()/m),ami_type=ami([T[v] for v in N],[lab[v] for v in N]))
def init():
    global d,st,t,S,T,I,J; d,st,t,S,T=setup(False); I,J=pairs_public(S)
def job(a):
    w,i,nulls=a; off=~np.eye(KS,dtype=bool); out=[]
    x=st if w=='real' else make(w,S,d,st,KS,20000+i)[1]
    for nl in nulls:
        idx,b,_=S.I[nl]; C,P,ps,pg=pub(x,I,J,idx,b,KS,1000,i+1)
        A=(ps<.05)&(P>0)&off; B=(pg<.05)&off
        np.random.seed(i); ii=np.random.permutation(KS)
        out.append(dict(world=w,sim=i,null=nl,pairs=len(I),conservative_edges=int(B.sum()),single=int((A&(C==1)).sum()),**netsum(A,P,T)))
    return out
if __name__=='__main__':
    init(); print('raw labels',len(d),'public-rule pairs',len(I))
    J_=[('real',i,['global','date','recording','bout','variant']) for i in range(20)]+[(w,i,['global','date','recording','bout']) for w in ['G_iid','D_iid','R_iid','R_runs','D_runs'] for i in range(100)]
    with mp.get_context('fork').Pool(2,init,maxtasksperchild=40) as Pl: R=[x for y in Pl.imap_unordered(job,J_,chunksize=2) for x in y]
    R=pd.DataFrame(R); R.to_csv(D+'/sub_public_rule.csv',index=False)
    print(R.groupby(['world','null'])[['edges','cross_edges','conservative_edges','single','same_type','modularity','clustering','communities','ami_type']].mean().round(3).to_string())
    # our stricter test: joined whistles, counts, family = cross-type sub-type pairs with expected >= 1 from marginals
    d,st,t,S,T=setup(True); n=np.bincount(st,minlength=KS); E=np.outer(n,n)*S.f.sum()/len(d)**2
    X=(T[:,None]!=T[None,:]); W=(~X)&~np.eye(KS,dtype=bool); res={}
    for nl in ['global','date','recording','bout','variant','global_runs','rec_runs']:
        Rr=S.null(st,nl,k=KS,nperm=50000,sd=3,thin=2)
        for nm,m in [('cross-type',X&(E>=1)),('within-type',W&(E>=1))]:
            q=bh(Rr['p'],m); L=[f"{SHORT[T[a]]}_{a}>{SHORT[T[b]]}_{b}({Rr['obs'][a,b]}/{Rr['mean'][a,b]:.1f})" for a,b in zip(*np.where((q<.05)&m))]
            print(f"\n{nl:12s} {nm:12s} tests {m.sum()} BH {len(L)} p<.05 {((Rr['p']<.05)&m).sum()}",' '.join(L[:40])); res[nl,nm]=(int(m.sum()),L)
    pickle.dump(res,open(D+'/sub.pkl','wb'))
