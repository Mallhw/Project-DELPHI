import glob, numpy as np, pandas as pd
from sklearn.decomposition import PCA; from sklearn.neighbors import NearestNeighbors
C = '/Users/matt/Worker/data/delphi-models'
Us = [np.load(f, allow_pickle=True) for f in sorted(glob.glob(f'{C}/w2v_unlabelled/*.npz'))]
EU = np.concatenate([u['L4'] for u in Us]).astype(np.float32)
MU = pd.DataFrame({c: np.concatenate([u[c] for u in Us]) for c in ['segment', 'year', 'hydrophone', 't0', 't1', 'det_conf']})
# check against the earlier sample embedding
A = pd.read_parquet(f'{C}/cmp_cache/all_meta.parquet'); EA = np.load(f'{C}/cmp_cache/all_w2v_L4.npy')
MU['id'] = MU.segment + '@' + MU.t0.round(1).map('{:.1f}'.format); pos = pd.Series(np.arange(len(MU)), index=MU.id)
s = A[A.source == 'unlabelled']; s = s[s.id.isin(pos.index)].iloc[:2000]; a, b = EA[s.index], EU[pos[s.id].to_numpy()]
cos = (a * b).sum(1) / np.linalg.norm(a, axis=1) / np.linalg.norm(b, axis=1); print('new vs earlier sample: matched', len(s), 'median cosine', np.median(cos).round(4))
L = A[A.source == 'labelled'].reset_index(drop=True); EL = EA[A.source == 'labelled']
W = pd.read_csv('/Users/matt/.claude/jobs/8f945097/tmp/delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv')
L = L.merge(W[['whistle_id', 'type']], left_on='id', right_on='whistle_id', how='left')
M = pd.concat([L.assign(group='labelled 2019–20', year=0, hydrophone='ch0')[['id', 'type', 'group', 'year', 'hydrophone']],
               MU.assign(type=None, group=MU.year.astype(str) + ' ' + MU.hydrophone.str.replace('channel_', 'ch'))[['id', 'type', 'group', 'year', 'hydrophone']]], ignore_index=True)
E = np.vstack([EL, EU]); print('total', E.shape, M.group.value_counts().to_dict())
# correction: standardise each recording group (year x hydrophone; labelled clips their own group)
Ec = E.copy()
for g, ix in M.groupby('group').indices.items(): Ec[ix] = (E[ix] - E[ix].mean(0)) / (E[ix].std(0) + 1e-6)
np.save(f'{C}/cmp_cache/all162k_raw.npy', E); np.save(f'{C}/cmp_cache/all162k_corr.npy', Ec); M.to_parquet(f'{C}/cmp_cache/all162k_meta.parquet')
rng = np.random.default_rng(0); sub = rng.choice(len(M), 30000, replace=False)
for nm, X in [('raw', E), ('corrected', Ec)]:
    Z = PCA(50, random_state=0).fit(X[sub]).transform(X); np.save(f'{C}/cmp_cache/all162k_pca50_{nm}.npy', Z.astype(np.float32))
    u = sub[M.year.to_numpy()[sub] > 0]; nn = NearestNeighbors(n_neighbors=11).fit(Z[u]); _, I = nn.kneighbors(Z[u]); yv = M.year.to_numpy()[u]
    same = pd.Series((yv[I[:, 1:]] == yv[:, None]).mean(1)).groupby(yv).mean(); base = pd.Series(yv).value_counts(normalize=True)
    # labelled dolphins still separable? kNN accuracy among labelled points (6 main types)
    lab = np.where(M.type.isin(['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'NSW_1']))[0]; nl = NearestNeighbors(n_neighbors=11).fit(Z[lab]); _, J = nl.kneighbors(Z[lab]); t = M.type.to_numpy()[lab]
    acc = np.mean([pd.Series(t[j[1:]]).mode()[0] == t[i] for i, j in enumerate(J)])
    print(f'{nm}: same-year neighbours (unlabelled, PCA50)', {int(k): f'{v:.2f} (chance {base[k]:.2f})' for k, v in same.items()}, '| labelled 10-NN accuracy', round(acc, 3))
