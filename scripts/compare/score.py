import numpy as np, pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.cluster import KMeans
from sklearn.metrics import f1_score, accuracy_score, adjusted_rand_score as ARI, normalized_mutual_info_score as NMI
C='/Users/matt/Worker/data/delphi-models'
M=pd.read_csv(f'{C}/ast_probe_cache/meta.csv'); y=M.label.to_numpy(); sp=M.split.to_numpy(); tr,va,te=sp=='train',sp=='validation',sp=='test'
if va.sum()==0: va=sp=='val'
F={}
E=np.load(f'{C}/ast_probe_cache/emb_slowed.npy'); F.update({f'ast_L{k}':E[:,k] for k in range(E.shape[1])})
for m in ['perch','effnet','beats','w2v']: F.update(dict(np.load(f'{C}/cmp_cache/{m}.npz')))
rows=[]
for name,X in F.items():
    sc=StandardScaler().fit(X[tr]); Xs=sc.transform(X)
    best=max(((f1_score(y[va],LogisticRegression(C=c,max_iter=3000).fit(Xs[tr],y[tr]).predict(Xs[va]),average='macro'),c) for c in [0.001,0.01,0.1,1]))
    clf=LogisticRegression(C=best[1],max_iter=3000).fit(Xs[tr|va],y[tr|va]); p=clf.predict(Xs[te])
    Z=PCA(50,random_state=0).fit_transform(StandardScaler().fit_transform(X)); km=KMeans(6,n_init=10,random_state=0).fit_predict(Z)
    rows.append(dict(feature=name,model=name.split('_')[0],val_f1=best[0],test_f1=f1_score(y[te],p,average='macro'),test_acc=accuracy_score(y[te],p),ARI=ARI(y,km),NMI=NMI(y,km)))
R=pd.DataFrame(rows); R.to_csv(f'{C}/cmp_cache/scores.csv',index=False)
# per model: layer chosen by validation F1 (no peeking at test); clustering reported for that layer and the best layer
out=[]
for m,g in R.groupby('model'):
    b=g.loc[g.val_f1.idxmax()]; out.append(dict(model=m,chosen=b.feature,val_f1=b.val_f1,test_f1=b.test_f1,test_acc=b.test_acc,ARI=b.ARI,NMI=b.NMI,best_NMI_any_layer=g.NMI.max(),best_NMI_layer=g.loc[g.NMI.idxmax(),'feature']))
print(pd.DataFrame(out).sort_values('test_f1',ascending=False).round(3).to_string(index=False))
