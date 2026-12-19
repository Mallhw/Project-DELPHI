# (c) Are the 2021 upsweep's elements (low gentle start, then the long rise) ones that known dolphins use?
import pickle, numpy as np, pandas as pd
from sklearn.neighbors import NearestNeighbors
FEAT = ['f0', 'f1', 'ldur', 'curv']; SW = ['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'SW_Dana', 'SW_Shy']
D = pickle.load(open('dict_theta1.0.pkl', 'rb')); gp, mu, sd = D['gp'], D['mu'], D['sd']
E = pd.read_parquet('elements_theta1.0.parquet'); S = pd.read_parquet('S_theta1.0.parquet')
Z = lambda d: ((d[FEAT] - mu) / sd).to_numpy()
lab = E[E.type.str.startswith(('SW', 'NSW'))].reset_index(drop=True); held = lab[lab.type.isin(SW) & ~lab.wid.isin(set(S.wid))]   # not used to fit the dictionary
B = E[E.type == '2021_upsweep'].copy().reset_index(drop=True)
# roles: MAIN RISE = the longest rise element of each loop; LOW START = elements before it that end below 5.8 kHz
B['role'] = 'other'
for w, g in B.groupby('wid'):
    r = g[g.cls == 1]
    if not len(r): continue
    m = (2 ** r.ldur).idxmax(); B.loc[m, 'role'] = 'main rise'
    pre = g[(g.pos < B.loc[m, 'pos']) & (2 ** g.f1 < 5.8)]; B.loc[pre.index, 'role'] = 'low start'
ll_ref = gp.score_samples(Z(held)); B['ll'] = gp.score_samples(Z(B)); B['ll_pct'] = [(ll_ref < v).mean() for v in B.ll]
B['c'] = gp.predict(Z(B))
# nearest labelled elements (all labelled incl. non-signature), and how far vs labelled->labelled (other whistle) distances
Xl = Z(lab); nn = NearestNeighbors(n_neighbors=11).fit(Xl); d, i = nn.kneighbors(Z(B), n_neighbors=10)
B['nn_d'] = d[:, 0]; B['votes'] = [pd.Series(lab.type.to_numpy()[r]).str.replace('SW_', '').value_counts().to_dict() for r in i]
dh, ih = nn.kneighbors(Z(held), n_neighbors=11); ref = np.array([next(dd for dd, ii in zip(dr, ir) if lab.wid[ii] != w) for dr, ir, w in zip(dh, ih, held.wid)])
B['nn_pct'] = [(ref < v).mean() for v in B.nn_d]
C = pd.read_csv('clusters_theta1.0.csv').set_index('c')
print(f'2021 loops: {B.wid.nunique()}; elements per loop median {B.groupby("wid").size().median():.0f}; held-out labelled elements for reference: {len(held)}')
for role in ['low start', 'main rise']:
    g = B[B.role == role]
    print(f'\n== {role}: n={len(g)} (in {g.wid.nunique()} loops) | start {2 ** g.f0.median():.1f} kHz -> end {2 ** g.f1.median():.1f} kHz, {1000 * 2 ** g.ldur.median():.0f} ms; class',
          g.cls.map({1: "rise", 0: "flat", -1: "fall"}).value_counts(normalize=True).round(2).to_dict())
    print(f'   typicality under the known dictionary: median percentile of held-out labelled elements = {g.ll_pct.median():.0%} (50% = as typical as a known element; <5% = unusual); share below 5th pct: {(g.ll_pct < .05).mean():.0%}')
    print(f'   distance to nearest labelled element: median percentile vs labelled->labelled = {g.nn_pct.median():.0%}; share beyond 95th pct: {(g.nn_pct > .95).mean():.0%}')
    vc = g.c.value_counts(normalize=True).head(3)
    for c, v in vc.items(): print(f'   cluster {c} ({v:.0%}): {C.loc[c, "kind"]}, {C.loc[c, "start_kHz"]:.1f}->{C.loc[c, "end_kHz"]:.1f} kHz, {C.loc[c, "dur_ms"]:.0f} ms; used by: {C.loc[c, "users"]}')
    tv = pd.Series([k for v in g.votes for k, n in v.items() for _ in range(n)]).value_counts(normalize=True).round(2).head(5).to_dict(); print('   nearest-10 labelled element votes:', tv)
B.to_parquet('bout2021_elements.parquet')
