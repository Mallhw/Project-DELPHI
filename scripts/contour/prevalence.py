import numpy as np, pandas as pd
from sklearn.neighbors import NearestNeighbors
cc = [f'c{i}' for i in range(30)]; emb = lambda D: np.c_[D[cc].to_numpy(), 2 * np.log(D.dur.to_numpy())]
B = pd.read_parquet('contour/bout_contours.parquet'); B = B[(B.dur >= .3) & (B.dur <= 1.2)]; B['ev'] = B.id.str.split('#').str[0]
Q = pd.read_parquet('contour/ordinary_contours.parquet'); L = pd.read_parquet('contour/labelled_contours.parquet')
xb = emb(B); nb = NearestNeighbors(n_neighbors=12).fit(xb)
# threshold: distance from a bout whistle to its nearest bout whistle from a DIFFERENT event (so repeats within one bout don't count), 90th percentile
d, i = nb.kneighbors(xb); ev = B.ev.to_numpy(); dd = np.array([next((dk for dk, ik in zip(d[k], i[k]) if ev[ik] != ev[k]), np.nan) for k in range(len(B))]); thr = np.nanpercentile(dd, 90)
print(f'threshold (90th pct of bout-to-other-bout distance): {thr:.2f}')
def share(X): return (NearestNeighbors(n_neighbors=1).fit(xb).kneighbors(emb(X))[0][:, 0] < thr)
q = share(Q); print('ordinary (non-bout-region) whistles that match the bout whistle, by year/hydrophone:'); print(pd.Series(q).groupby([Q.year.to_numpy(), Q.hyd.to_numpy()]).agg(['mean', 'sum', 'size']).round(3).to_string())
l = share(L); print('\nlabelled 2019-20 whistles that match:', f'{l.mean():.3%} ({l.sum()} of {len(L)})', pd.Series(L.type[l]).value_counts().to_dict())
