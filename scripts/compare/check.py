import numpy as np, pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, confusion_matrix
C='/Users/matt/Worker/data/delphi-models'; M=pd.read_csv(f'{C}/ast_probe_cache/meta.csv'); y=M.label.to_numpy(); sp=M.split.to_numpy()
tr,va,te=sp=='train',sp=='validation',sp=='test'; S=pd.read_csv(f'{C}/cmp_cache/scores.csv').set_index('feature')
F=dict(np.load(f'{C}/cmp_cache/w2v.npz')); F.update(dict(np.load(f'{C}/cmp_cache/perch.npz'))); E=np.load(f'{C}/ast_probe_cache/emb_slowed.npy'); F['ast_L7']=E[:,7]
P={}
for f in ['w2v_L4','perch_default','ast_L7']:
    X=StandardScaler().fit(F[f][tr|va]).transform(F[f]); c=[0.001,0.01,0.1,1][0]
    best=max([0.001,0.01,0.1,1],key=lambda c:f1_score(y[va],LogisticRegression(C=c,max_iter=3000).fit(X[tr],y[tr]).predict(X[va]),average='macro'))
    P[f]=LogisticRegression(C=best,max_iter=3000).fit(X[tr|va],y[tr|va]).predict(X[te])
yt=y[te]; rng=np.random.default_rng(0); N=['NSW_1','Luna','Nana','Neo','Nikita','Yosefa']
for a,b in [('w2v_L4','ast_L7'),('w2v_L4','perch_default'),('perch_default','ast_L7')]:
    d=[];
    for _ in range(2000):
        i=rng.integers(0,len(yt),len(yt)); d.append(f1_score(yt[i],P[a][i],average='macro')-f1_score(yt[i],P[b][i],average='macro'))
    d=np.array(d); print(f'{a} minus {b}: {d.mean():+.3f}  95% CI [{np.percentile(d,2.5):+.3f}, {np.percentile(d,97.5):+.3f}]')
# combine w2v + perch
X=np.hstack([StandardScaler().fit(F[f][tr|va]).transform(F[f]) for f in ['w2v_L4','perch_default']])
best=max([0.001,0.01,0.1],key=lambda c:f1_score(y[va],LogisticRegression(C=c,max_iter=3000).fit(X[tr],y[tr]).predict(X[va]),average='macro'))
p=LogisticRegression(C=best,max_iter=3000).fit(X[tr|va],y[tr|va]).predict(X[te]); print('w2v+perch combined test F1',round(f1_score(yt,p,average='macro'),3))
for f in P:
    cm=confusion_matrix(yt,P[f]); print(f, 'per-class recall', dict(zip(N,(cm.diagonal()/cm.sum(1)).round(2))), '| Nana<->Yosefa errors', cm[2,5]+cm[5,2], 'of', (cm.sum()-cm.trace()))
