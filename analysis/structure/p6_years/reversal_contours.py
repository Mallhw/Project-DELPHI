import numpy as np, pandas as pd
cc = [f'c{i}' for i in range(30)]
L = pd.read_parquet('contour/labelled_contours.parquet'); C = pd.read_parquet('structure/p6_years/contours.parquet')
ok = lambda D: (D.dur >= .2) & (D[cc].median(axis=1) > 4.3); L, C = L[ok(L)], C[ok(C)].copy(); C['grp'] = C.year.astype(str) + ' ' + C.hyd.str.replace('channel_', 'ch')
Cr = C.copy(); Cr[cc] = C[cc[::-1]].to_numpy()
d = lambda D, m, md: np.abs(D[cc].to_numpy() - m).mean(1) + np.abs(np.log(D.dur.to_numpy() / md))
for name, X in [('AS RECORDED', C), ('TIME-REVERSED', Cr)]:
    rows = []
    for ty in ['SW_Luna', 'SW_Neo', 'SW_Nana', 'SW_Yosefa', 'SW_Dana', 'NSW_1', 'NSW_3']:
        g = L[L.type == ty]; m = g[cc].median().to_numpy(); md = g.dur.median(); thr = np.quantile(d(g, m, md), .5)
        r = {'type': ty.replace('SW_', ''), 'labelled(expected)': .5 * (L.type == ty).mean() + (d(L[L.type != ty], m, md) < thr).mean() * (1 - (L.type == ty).mean())}
        for grp, h in X.groupby('grp'): r[grp] = (d(h, m, md) < thr).mean()
        rows.append(r)
    print(f'\n== {name}: % matching each labelled-type template ==')
    print((pd.DataFrame(rows).set_index('type') * 100).round(1).to_string())
# simple direction summary: share of contours that fall (end < start by >1 kHz) vs rise
C['dirn'] = np.sign(C.c29 - C.c0).where((C.c29 - C.c0).abs() > 1, 0); L['dirn'] = np.sign(L.c29 - L.c0).where((L.c29 - L.c0).abs() > 1, 0)
print('\nshare falling / rising (>1 kHz net change):'); print(f'  labelled: falling {np.mean(L.dirn < 0):.0%}, rising {np.mean(L.dirn > 0):.0%}')
for grp, h in C.groupby('grp'): print(f'  {grp:9s}: falling {np.mean(h.dirn < 0):.0%}, rising {np.mean(h.dirn > 0):.0%} (n={len(h)})')
