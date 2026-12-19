# Independent check of the 'turnover' claim: per-type template, 50% recall on labelled, false-positive rate from other labelled types.
import numpy as np, pandas as pd
cc = [f'c{i}' for i in range(30)]
L = pd.read_parquet('contour/labelled_contours.parquet'); C = pd.read_parquet('structure/p6_years/contours.parquet')
ok = lambda D: (D.dur >= .2) & (D[cc].median(axis=1) > 4.3)
L, C = L[ok(L)], C[ok(C)]; C['grp'] = C.year.astype(str) + ' ' + C.hyd.str.replace('channel_', 'ch')
d = lambda D, m, md: np.abs(D[cc].to_numpy() - m).mean(1) + np.abs(np.log(D.dur.to_numpy() / md))
rows = []
for ty in ['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'SW_Dana', 'NSW_1']:
    g = L[L.type == ty]; m = g[cc].median().to_numpy(); md = g.dur.median(); thr = np.quantile(d(g, m, md), .5)
    fp = (d(L[L.type != ty], m, md) < thr).mean(); share = (L.type == ty).mean(); r = {'type': ty.replace('SW_', ''), 'labelled share': share, 'FP rate': fp, 'expected if unchanged': .5 * share + fp * (1 - share)}
    for grp, h in C.groupby('grp'): r[f'{grp} (n={len(h)})'] = (d(h, m, md) < thr).mean()
    rows.append(r)
R = pd.DataFrame(rows).set_index('type'); pd.set_option('display.width', 250); print((R * 100).round(1).to_string())
