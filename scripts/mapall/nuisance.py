import numpy as np, pandas as pd
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as LDA; from sklearn.decomposition import PCA; from sklearn.neighbors import NearestNeighbors
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; M = pd.read_parquet(f'{C}/all162k_meta.parquet'); E = np.load(f'{C}/all162k_corr.npy')
rng = np.random.default_rng(0); un = np.where(M.year > 0)[0]
fit = np.concatenate([rng.choice(ix, min(len(ix), 4000), replace=False) for ix in M.iloc[un].groupby('group').indices.values() for ix in [un[ix]]])
lda = LDA().fit(E[fit], M.group.to_numpy()[fit]); Q, _ = np.linalg.qr(lda.scalings_[:, :7])          # up to 7 group-separating directions
sub = rng.choice(len(M), 30000, replace=False); lab = np.where(M.type.isin(['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'NSW_1']))[0]; t = M.type.to_numpy()[lab]
def score(X, nm):
    Z = PCA(50, random_state=0).fit(X[sub]).transform(X); u = sub[M.year.to_numpy()[sub] > 0]; yv = M.year.to_numpy()[u]
    _, I = NearestNeighbors(n_neighbors=11).fit(Z[u]).kneighbors(Z[u]); same = (yv[I[:, 1:]] == yv[:, None]).mean(1).mean()
    _, J = NearestNeighbors(n_neighbors=11).fit(Z[lab]).kneighbors(Z[lab]); acc = np.mean([pd.Series(t[j[1:]]).mode()[0] == t[i] for i, j in enumerate(J)])
    # do unlabelled 2019-20 points land near labelled points? (same setup, so they should)
    e19 = np.where(M.year.isin([2019, 2020]))[0]; e19 = rng.choice(e19, 3000, replace=False); e21 = rng.choice(np.where(M.year >= 2021)[0], 3000, replace=False)
    nl = NearestNeighbors(n_neighbors=1).fit(Z[lab]); d19 = np.median(nl.kneighbors(Z[e19])[0]); d21 = np.median(nl.kneighbors(Z[e21])[0])
    print(f'{nm:28s} same-year neighbours {same:.2f} | labelled 10-NN acc {acc:.3f} | dist to nearest labelled: 2019-20 {d19:.1f}, 2021+ {d21:.1f}'); return Z
score(E, 'per-group standardised'); 
for k in [3, 7]:
    q = Q[:, :k]; Xk = E - (E @ q) @ q.T; Z = score(Xk, f'+ remove {k} group directions')
np.save(f'{C}/all162k_pca50_nuis.npy', Z.astype(np.float32))
