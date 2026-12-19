import sys, numpy as np, pandas as pd; sys.path.insert(0, 'structure'); from common import load
from scipy.stats import combine_pvalues
rng = np.random.default_rng(0); W = load()
W['ctx'] = np.where(W.prev_type.isna() | (W.gap > 10), 'start', np.where(W.prev_type == W.type, 'repeat', 'switch')); W.loc[W.overlap, 'ctx'] = 'overlap'
def chi(lab, sub):
    t = pd.crosstab(lab, sub).to_numpy().astype(float); e = t.sum(1, keepdims=True) * t.sum(0, keepdims=True) / t.sum(); return ((t - e) ** 2 / (e + 1e-9)).sum()
ps = []
for ty in ['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'NSW_1']:
    D = W[(W.type == ty) & W.ctx.isin(['repeat', 'switch'])].copy()
    keep = D.groupby('recording').ctx.transform(lambda s: (s == 'repeat').any() and (s == 'switch').any()); D = D[keep]
    D['snrbin'] = pd.qcut(D.snr_db, 3, labels=False, duplicates='drop'); D['stratum'] = D.recording + '|' + D.snrbin.astype(str)
    lab = D.ctx.to_numpy(); sub = D.subtype.to_numpy(); obs = chi(lab, sub); idx = [np.where(D.stratum.to_numpy() == s)[0] for s in D.stratum.unique()]; null = []
    for _ in range(1000):
        l = lab.copy()
        for ix in idx: l[ix] = l[rng.permutation(ix)]
        null.append(chi(l, sub))
    p = (np.sum(np.array(null) >= obs) + 1) / 1001; ps.append(p)
    # first whistle of a run vs later: is the 'switch' effect just 'first in a run'? biggest subtype shifts
    t = pd.crosstab(D.subtype, D.ctx, normalize='columns'); t['diff'] = t.get('switch', 0) - t.get('repeat', 0); top = t['diff'].abs().sort_values(ascending=False).head(2)
    print(f'{ty}: sub-type depends on repeat/switch, permuting within recording x SNR tercile: p={p:.3f} (n={len(D)}); biggest shifts: ' + ', '.join(f'sub-type {k}: {t.loc[k, "repeat"]:.0%} repeat vs {t.loc[k, "switch"]:.0%} switch' for k in top.index))
print(f'combined (Fisher) across the 6 types: p={combine_pvalues(ps, method="fisher")[1]:.4f}')
