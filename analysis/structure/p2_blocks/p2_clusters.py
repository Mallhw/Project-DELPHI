# Which element types are shared, and is the cross-dolphin closeness driven by trivial elements (short flats)?
import numpy as np, pandas as pd, pickle
from sklearn.neighbors import NearestNeighbors
from p2_analyse import load, fit, SW, FEAT
E, S, mu, sd = load(1.0); X = ((S[FEAT] - mu) / sd).to_numpy(); gp = fit(X, range(2, 41, 2), 0); S['c'] = gp.predict(X)
pickle.dump(dict(gp=gp, mu=mu, sd=sd), open('dict_theta1.0.pkl', 'wb'))
U = pd.crosstab(S.type, S.c, values=S.wid, aggfunc='nunique').fillna(0).div(S.groupby('type').wid.nunique(), axis=0)
rows = []
for c in sorted(S.c.unique()):
    g = S[S.c == c]; us = U[c][U[c] >= .10].sort_values(ascending=False)
    cl = g.cls.map({1: 'rise', 0: 'flat', -1: 'fall'}).value_counts(normalize=True)
    rows.append(dict(c=c, n=len(g), kind=f'{cl.index[0]} {cl.iloc[0]:.0%}', start_kHz=2 ** g.f0.median(), end_kHz=2 ** g.f1.median(), dur_ms=1000 * 2 ** g.ldur.median(),
                     n_users=len(us), users=', '.join(f"{t.replace('SW_', '')} {v:.0%}" for t, v in us.items())))
C = pd.DataFrame(rows).sort_values(['n_users', 'n'], ascending=False); C.to_csv('clusters_theta1.0.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 90); print(C.round(1).to_string(index=False))
# cross-dolphin nearest-element distance by element class and duration, real
typ = S.type.to_numpy(); d = np.zeros(len(S))
for t in SW:
    m = typ == t; d[m] = NearestNeighbors(n_neighbors=1).fit(X[~m]).kneighbors(X[m])[0][:, 0]
S['xnn'] = d; S['long'] = 2 ** S.ldur >= .08
print('\nmedian distance to nearest element of ANOTHER dolphin (real), by class x long(>=80 ms):')
print(S.groupby([S.cls.map({1: 'rise', 0: 'flat', -1: 'fall'}), 'long']).xnn.agg(['median', 'size']).round(3).to_string())
S.to_parquet('S_theta1.0.parquet')
