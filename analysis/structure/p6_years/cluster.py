import sys, numpy as np, pandas as pd, umap
sys.path.insert(0, 'structure/p6_years'); from common import cc, F, labelled
from sklearn.cluster import HDBSCAN
Q = pd.read_parquet('structure/p6_years/assigned.parquet'); L = labelled()
A = pd.concat([Q.assign(src='unl')[['ev', 'grp', 'k', 'ts', 'te', 'dur', 'upsweep', 'tier', 'pred'] + cc + ['src']],
               L.assign(src='lab', grp='labelled', ev=L.id, k=0, ts=0., te=L.dur, upsweep=False, tier='lab', pred=L.type)[['ev', 'grp', 'k', 'ts', 'te', 'dur', 'upsweep', 'tier', 'pred'] + cc + ['src']]], ignore_index=True)
Z = umap.UMAP(n_components=8, n_neighbors=30, min_dist=0.0, random_state=0).fit_transform(F(A))
A['cl'] = HDBSCAN(min_cluster_size=40, min_samples=10).fit_predict(Z); A.to_parquet('structure/p6_years/clustered.parquet')
G = ['labelled', '2019 ch0', '2020 ch0', '2021 ch0', '2023 ch0', '2023 ch1', '2024 ch0', '2024 ch1']; NG = A.groupby('grp').size()
lab_frac = (A.src == 'lab').mean(); print(f'clusters: {A.cl.max() + 1}; unclustered {(A.cl < 0).mean():.0%}; labelled share overall {lab_frac:.0%}')
# repeat within event: for events with >=2 contours, P(two contours of the event share this cluster) vs chance
U = A[A.src == 'unl']; rows = []
for c, g in A[A.cl >= 0].groupby('cl'):
    m = g[cc].median().to_numpy(); per = (g.groupby('grp').size() / NG * 1000).reindex(G).fillna(0).round(1)
    labmix = g[g.src == 'lab'].pred.value_counts(normalize=True).head(2).round(2).to_dict()
    gu = g[g.src == 'unl']; evc = gu.groupby('ev').size(); multi = U.groupby('ev').size(); multi = multi[multi >= 2]
    rep = (evc.reindex(multi.index).fillna(0) >= 2).mean(); p = len(gu) / len(U); exp = 1 - (1 - p) ** 2  # crude chance that 2 contours both in c
    rows.append(dict(cl=c, n=len(g), lab_share=(g.src == 'lab').mean(), lab_types=labmix, start=m[0], mid=m[15], end=m[-1], dur=g.dur.median(), upsweep=g.upsweep.mean(),
                     rep_events=round(rep, 3), rep_chance=round(p * p, 4), **{f'r {k}': v for k, v in per.items()}))
C = pd.DataFrame(rows).sort_values('lab_share'); C.to_csv('structure/p6_years/clusters.csv', index=False)
pd.set_option('display.width', 250); print(C.round(2).to_string(index=False))
