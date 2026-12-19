from common import *; from clf import *; import pickle
from sklearn.ensemble import HistGradientBoostingClassifier as HG
from sklearn.model_selection import GroupKFold
m=meta(); Z=np.load(OUT+"lab.npz"); TT=pickle.load(open(OUT+"templates.pkl","rb"))
def build(T,lab):
    X=[];M=[]
    for i in range(len(m)):
        a=Z[str(i)]; L,v=prep(a[0],a[1]/100)
        H=cand(L,v,T)
        for r,(s,d,c) in enumerate(H[:4]):
            f=feats(L,v,s,d,c)
            if f is not None: X.append(f); M.append((i,s,d,c,r))
    M=pd.DataFrame(M,columns=["i","s","d","c","rank"]); M["label"]=m.label[M.i].values; M["split"]=m.split[M.i].values; M["name"]=m.name[M.i].values; M["y"]=M.label==lab; return np.array(X),M
def ens(X,y,w): return [HG(max_iter=150,learning_rate=.06,max_leaf_nodes=12,l2_regularization=3,random_state=s,class_weight="balanced").fit(X,y) for s in range(3)]
pp=lambda E,X: np.mean([e.predict_proba(X)[:,1] for e in E],0)
if __name__=="__main__":
    MOD={}
    for lab in TT:
        X,M=build(TT[lab],lab); tr=(M.split=="train")&((M["rank"]==0)|~M.y); E=ens(X[tr],M.y[tr],None); M["p"]=pp(E,X); MOD[lab]=E
        # clip-level on held-out
        h=M[M.split!="train"].sort_values("p").groupby("i").tail(1); N=m[m.split!="train"]; npos=(N.label==lab).sum()
        print(f"\n{lab}: held-out n={len(N)} positives={npos}")
        for t in (.5,.7,.8,.9,.95): q=h[h.p>t]; print(f"  p>{t}: matched {len(q)}, precision {q.y.mean():.2f}, recall {q.y.sum()/npos:.2f}, false rate among others {(~q.y).sum()/(len(N)-npos):.3f}", q.label[~q.y].value_counts().to_dict())
        M.to_parquet(OUT+f"clf_{lab}.parquet")
    pickle.dump(MOD,open(OUT+"clf.pkl","wb"))
