import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; M = pd.read_parquet(f'{C}/all162k_meta.parquet'); Y = np.load(f'{C}/all162k_tsne.npy')
TY = {'SW_Luna': ('Luna', '#257de0'), 'SW_Neo': ('Neo', '#f47230'), 'SW_Nikita': ('Nikita', '#00b894'), 'NSW_1': ('NSW 1', '#f2a600'), 'SW_Yosefa': ('Yosefa', '#ee7fac'), 'SW_Nana': ('Nana', '#008a17'), 'SW_Dana': ('Dana', '#6a4ce2'), 'SW_Shy': ('Shy', '#ec4647')}
fig = plt.figure(figsize=(20, 12), facecolor='white'); gs = fig.add_gridspec(2, 5, height_ratios=[1.5, 1], hspace=.22, wspace=.1)
a = fig.add_subplot(gs[0, 1:4]); a.scatter(Y[:, 0], Y[:, 1], s=.4, c='#dcdcdc', lw=0, rasterized=True)
for t, (nm, col) in TY.items():
    ix = np.where(M.type == t)[0]; a.scatter(Y[ix, 0], Y[ix, 1], s=2.5, c=col, lw=0, alpha=.85, label=f'{nm} · {len(ix):,}', rasterized=True)
    if len(ix) > 50: a.annotate(nm, np.median(Y[ix], 0), ha='center', fontsize=10, weight='bold', bbox=dict(boxstyle='round,pad=0.2', fc='white', ec=col, lw=1.5, alpha=.9))
a.set_title(f'A. All {len(M):,} whistles; labelled 2019–20 whistles coloured by expert label, unlabelled in grey', loc='left', fontsize=12)
a.legend(loc='upper left', bbox_to_anchor=(1.01, 1), markerscale=4, fontsize=9, frameon=False)
xl, yl = a.get_xlim(), a.get_ylim()
for i, y in enumerate([2019, 2020, 2021, 2023, 2024]):
    b = fig.add_subplot(gs[1, i]); b.scatter(Y[::4, 0], Y[::4, 1], s=.3, c='#e3e3e3', lw=0, rasterized=True); ix = np.where(M.year == y)[0]
    b.scatter(Y[ix, 0], Y[ix, 1], s=.6 if len(ix) > 20000 else 1.2, c='#257de0', lw=0, alpha=.45, rasterized=True)
    b.set_title(f'{chr(66 + i)}. Unlabelled {y} · n={len(ix):,}', loc='left', fontsize=10); b.set_xlim(xl); b.set_ylim(yl)
for ax in fig.axes: ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
fig.suptitle('Map of every whistle: dolphin wav2vec2 (layer 4) → per-group standardised → PCA 50 → t-SNE', x=0.01, ha='left', fontsize=15, weight='bold')
fig.text(0.01, 0.02, 'Nearby = similar. Distances between far-apart islands are not meaningful. Data: OpenWhistle (Sumbre lab, CC BY 4.0).', fontsize=9, color='#666')
fig.savefig('share/tsne_all_whistles.png', dpi=120, bbox_inches='tight')
# how much of each year lands in "labelled territory"? share of points whose 15 nearest map neighbours include a labelled whistle
from sklearn.neighbors import NearestNeighbors
lab = M.type.notna().to_numpy(); _, I = NearestNeighbors(n_neighbors=16).fit(Y).kneighbors(Y)
near = lab[I[:, 1:]].any(1); print(pd.Series(near).groupby(M.year.to_numpy()).mean().round(3).to_dict())
