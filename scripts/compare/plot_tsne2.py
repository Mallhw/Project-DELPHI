import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sklearn.neighbors import NearestNeighbors
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; D = pd.read_parquet(f'{C}/tsne_points.parquet')
L = D[D.source == 'labelled']; U = D[D.source == 'unlabelled'].copy(); U['year'] = U.year.astype(int)
TY = {'SW_Luna': ('Luna', '#257de0'), 'SW_Neo': ('Neo', '#f47230'), 'SW_Nikita': ('Nikita', '#00b894'), 'NSW_1': ('NSW 1', '#f2a600'),
      'SW_Yosefa': ('Yosefa', '#ee7fac'), 'SW_Nana': ('Nana', '#008a17'), 'SW_Dana': ('Dana', '#6a4ce2'), 'SW_Shy': ('Shy', '#ec4647')}
plt.rcParams.update({'font.size': 10, 'text.color': '#191919', 'axes.labelcolor': '#666666'})
fig = plt.figure(figsize=(18, 9), facecolor='white'); gs = fig.add_gridspec(2, 5, width_ratios=[1.25, 1.25, 1, 1, 1], hspace=.22, wspace=.12)
a = fig.add_subplot(gs[:, :2]); o = L[~L.type.isin(TY)]; a.scatter(o.x, o.y, s=4, c='#b0b0b0', lw=0, label=f'Other NSW (2, 3) · {len(o)}')
for t, (nm, col) in TY.items():
    g = L[L.type == t]; a.scatter(g.x, g.y, s=4, c=col, lw=0, alpha=.8, label=f'{nm} · {len(g):,}')
    off = {'Shy': (-6, 4), 'Yosefa': (3, -4)}.get(nm, (0, 0))
    a.annotate(nm, (g.x.median() + off[0], g.y.median() + off[1]), ha='center', va='center', fontsize=10, weight='bold', bbox=dict(boxstyle='round,pad=0.2', fc='white', ec=col, lw=1.5, alpha=.9))
a.set_title(f'A. Labelled whistles 2019–2020 (n={len(L):,}), by expert label', loc='left', fontsize=12)
a.legend(loc='upper center', bbox_to_anchor=(0.5, -0.01), ncol=5, fontsize=8.5, markerscale=3, frameon=False)
xl, yl = (D.x.min() - 3, D.x.max() + 3), (D.y.min() - 3, D.y.max() + 3); a.set_xlim(xl); a.set_ylim(yl)
# how strongly do unlabelled points group by year? share of 10 nearest neighbours (among unlabelled) from the same year
nn = NearestNeighbors(n_neighbors=11).fit(U[['x', 'y']]); _, I = nn.kneighbors(U[['x', 'y']]); yv = U.year.to_numpy()
same = (yv[I[:, 1:]] == yv[:, None]).mean(1); share = pd.Series(same).groupby(yv).mean(); base = U.year.value_counts(normalize=True)
pan = [(2019, 'ch0'), (2020, 'ch0'), (2021, 'ch0'), (2023, 'ch0–2'), (2024, 'ch0–1')]
for k, (yr, ch) in enumerate(pan):
    b = fig.add_subplot(gs[k // 3, 2 + k % 3]); b.scatter(D.x, D.y, s=1.5, c='#e7e7e7', lw=0)
    g = U[U.year == yr]; b.scatter(g.x, g.y, s=3, c='#257de0', lw=0, alpha=.7)
    b.set_title(f'{chr(66 + k)}. {yr} · {ch} · n={len(g):,}\nsame-year nbrs {share[yr]:.0%} · chance {base[yr]:.0%}', loc='left', fontsize=9)
    b.set_xlim(xl); b.set_ylim(yl)
b = fig.add_subplot(gs[1, 4]); b.scatter(D.x, D.y, s=1.5, c='#e7e7e7', lw=0); g = U[U.year == 2023]
for ch, col, nm in [('channel_0', '#257de0', 'ch0'), ('channel_1', '#f47230', 'ch1'), ('channel_2', '#6a4ce2', 'ch2')]:
    h = g[g.hydrophone == ch]; b.scatter(h.x, h.y, s=3, c=col, lw=0, alpha=.7, label=f'{nm} · {len(h):,}')
b.set_title('G. 2023 only,\nby hydrophone channel', loc='left', fontsize=9); b.legend(loc='lower left', fontsize=8, markerscale=3, frameon=False); b.set_xlim(xl); b.set_ylim(yl)
for ax in fig.axes: ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
fig.suptitle('Dolphin whistles in the OpenWhistle wav2vec2 embedding (layer 4) → PCA 50 → t-SNE   (grey = all points, for reference)', x=0.01, ha='left', fontsize=14, weight='bold')
fig.text(0.01, 0.01, 'Labelled = expert clips cut to the whistle (2019–20). Unlabelled = detector events in 0.4 s steps, sampled ≤2,500 per year from the shards labelled so far. t-SNE: nearby = similar; distances between far-apart islands are not meaningful.', fontsize=8.5, color='#666666')
fig.savefig('/Users/matt/.claude/jobs/8f945097/tmp/share/tsne_whistles.png', dpi=150, bbox_inches='tight'); print(share.round(3).to_dict(), base.round(3).to_dict())
