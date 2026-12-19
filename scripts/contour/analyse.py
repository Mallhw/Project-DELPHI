import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sklearn.neighbors import NearestNeighbors
L = pd.read_parquet('contour/labelled_contours.parquet'); B = pd.read_parquet('contour/bout_contours.parquet'); cc = [f'c{i}' for i in range(30)]
B = B[(B.dur >= .3) & (B.dur <= 1.2)].copy(); print('bout whistles kept (0.3–1.2 s):', len(B))
def X(D, shape=False):
    c = D[cc].to_numpy()
    if shape: c = np.log2(c); c = c - c.mean(1, keepdims=True); return np.c_[c * 4, np.log(D.dur.to_numpy())[:, None]]   # octaves*4 ≈ comparable weight
    return np.c_[c, 2 * np.log(D.dur.to_numpy())[:, None]]
for shape in [False, True]:
    XL, XB = X(L, shape), X(B, shape); t = L.type.to_numpy()
    nn = NearestNeighbors(n_neighbors=11).fit(XL); dL, iL = nn.kneighbors(XL); dB, iB = nn.kneighbors(XB, n_neighbors=10)
    acc = np.mean([pd.Series(t[r[1:]]).mode()[0] == t[k] for k, r in enumerate(iL)])
    votes = pd.Series([pd.Series(t[r]).mode()[0] for r in iB]).value_counts(normalize=True).round(2).to_dict()
    pct = np.mean(dB[:, 0][:, None] > dL[:, 1][None, :], axis=1)        # where each bout whistle's NN distance falls among labelled NN distances
    print(f"\n{'SHAPE ONLY (pitch-scale removed)' if shape else 'ABSOLUTE PITCH'}: labelled 10-NN accuracy {acc:.2f} (tracker sanity)")
    print('  nearest-known-type votes for bout whistles:', votes)
    print(f'  distance to nearest labelled whistle: bout median {np.median(dB[:, 0]):.3f} vs labelled-to-labelled median {np.median(dL[:, 1]):.3f}; bout whistles farther than 95% of labelled: {(pct > .95).mean():.0%}')
# median contours per type vs bout median, plus best pitch-scale factor
types = ['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'SW_Dana', 'SW_Shy', 'NSW_1', 'NSW_2', 'NSW_3']
bm = B[cc].median().to_numpy(); print('\nbout whistle: start %.1f kHz, end %.1f kHz, median duration %.2f s' % (bm[0], bm[-1], B.dur.median()))
rows = []
for ty in types:
    g = L[L.type == ty]
    if len(g) < 10: continue
    m = g[cc].median().to_numpy(); s = np.exp(np.mean(np.log(bm / m)))
    rows.append(dict(type=ty, n=len(g), start=m[0], end=m[-1], dur=g.dur.median(), abs_dist=np.mean(np.abs(bm - m)), best_scale=s, shape_dist_after_scaling=np.mean(np.abs(bm - m * s))))
R = pd.DataFrame(rows).sort_values('abs_dist'); print(R.round(2).to_string(index=False))
# figure
fig, ax = plt.subplots(2, 5, figsize=(20, 7.5), sharey=True); ax = ax.ravel(); u = np.linspace(0, 1, 30)
q1, q3 = B[cc].quantile(.25).to_numpy(), B[cc].quantile(.75).to_numpy()
for a, ty in zip(ax, R.type):
    g = L[L.type == ty]; m = g[cc].median().to_numpy(); a.fill_between(u, g[cc].quantile(.25), g[cc].quantile(.75), color='#257de0', alpha=.2); a.plot(u, m, color='#257de0', lw=2.5, label=ty.replace('SW_', '') + f' (n={len(g)})')
    a.fill_between(u, q1, q3, color='#f47230', alpha=.25); a.plot(u, bm, color='#f47230', lw=2.5, label='2021 bout whistle')
    r = R.set_index('type').loc[ty]; a.set_title(f"{ty.replace('SW_', '')}: Δ {r.abs_dist:.1f} kHz · scale ×{r.best_scale:.2f} → Δ {r.shape_dist_after_scaling:.1f}", fontsize=10, loc='left'); a.legend(fontsize=8, frameon=False, loc='upper left')
    a.set_xlabel('time (start → end)')
ax[0].set_ylabel('pitch (kHz)'); ax[5].set_ylabel('pitch (kHz)')
fig.suptitle('The 2021 bout whistle (orange, median ± IQR) vs each known whistle type (blue), same pitch tracker for both; sorted by distance', x=0.01, ha='left', fontsize=13, weight='bold')
fig.tight_layout(); fig.savefig('share/bout_vs_known.png', dpi=95)
