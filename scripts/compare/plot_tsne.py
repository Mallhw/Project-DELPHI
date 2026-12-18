import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler; from sklearn.decomposition import PCA; from sklearn.manifold import TSNE
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; D = pd.read_parquet(f'{C}/all_meta.parquet'); E = np.load(f'{C}/all_w2v_L4.npy')
W = pd.read_csv('/Users/matt/.claude/jobs/8f945097/tmp/delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv')
D = D.merge(W[['whistle_id', 'type', 'date']], left_on='id', right_on='whistle_id', how='left')
# check: batched embeddings vs the per-clip ones used in the model comparison
M = pd.read_csv('/Users/matt/Worker/data/delphi-models/ast_probe_cache/meta.csv'); ref = np.load(f'{C}/w2v.npz')['w2v_L4']
pos = pd.Series(np.arange(len(D)), index=D.id); B = E[pos[M.whistle].to_numpy()]
cos = (B * ref).sum(1) / np.linalg.norm(B, axis=1) / np.linalg.norm(ref, axis=1); print('batched vs per-clip cosine: median', np.median(cos).round(4), 'min', cos.min().round(4))
Z = PCA(50, random_state=0).fit_transform(StandardScaler().fit_transform(E)); print('PCA50 variance kept', round(PCA(50).fit(StandardScaler().fit_transform(E)).explained_variance_ratio_.sum(), 3))
T = TSNE(2, perplexity=40, init='pca', random_state=0).fit_transform(Z); D['x'], D['y'] = T[:, 0], T[:, 1]; D.to_parquet(f'{C}/tsne_points.parquet')
TY = {'SW_Luna': ('Luna', '#257de0'), 'SW_Neo': ('Neo', '#f47230'), 'SW_Nikita': ('Nikita', '#00b894'), 'NSW_1': ('NSW 1', '#f2a600'),
      'SW_Yosefa': ('Yosefa', '#ee7fac'), 'SW_Nana': ('Nana', '#008a17'), 'SW_Dana': ('Dana', '#6a4ce2'), 'SW_Shy': ('Shy', '#ec4647')}
YR = {2019: '#84b9f3', 2020: '#519ced', 2021: '#257de0', 2023: '#1b64be', 2024: '#0f4a96'}
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#c2c2c2', 'text.color': '#191919', 'axes.labelcolor': '#666666', 'xtick.color': '#666666', 'ytick.color': '#666666'})
fig, ax = plt.subplots(1, 2, figsize=(16, 7.6), facecolor='white')
L = D[D.source == 'labelled']; U = D[D.source == 'unlabelled']
a = ax[0]; o = L[~L.type.isin(TY)]; a.scatter(o.x, o.y, s=4, c='#b0b0b0', lw=0, label=f'Other NSW (NSW 2, 3) · {len(o)}')
for t, (nm, col) in TY.items():
    g = L[L.type == t]; a.scatter(g.x, g.y, s=4, c=col, lw=0, alpha=.8, label=f'{nm} · {len(g)}')
    a.annotate(nm, (g.x.median(), g.y.median()), ha='center', va='center', fontsize=10, weight='bold', color='#191919',
               bbox=dict(boxstyle='round,pad=0.2', fc='white', ec=col, lw=1.5, alpha=.9))
a.set_title(f'Labelled whistles 2019–2020 (n={len(L):,}), coloured by expert label', loc='left', fontsize=12)
a.legend(loc='lower left', fontsize=8.5, markerscale=3, frameon=False, ncol=2)
b = ax[1]; b.scatter(L.x, L.y, s=3, c='#e7e7e7', lw=0, label=f'Labelled 2019–20 (for reference) · {len(L):,}')
for yv, col in YR.items():
    g = U[U.year == yv]
    if len(g): b.scatter(g.x, g.y, s=4, c=col, lw=0, alpha=.7, label=f'{yv} · {len(g):,}')
b.set_title(f'Unlabelled detections (n={len(U):,} sampled), coloured by year', loc='left', fontsize=12)
b.legend(loc='lower left', fontsize=8.5, markerscale=3, frameon=False, title='Unlabelled, by year', title_fontsize=8.5)
for a in ax: a.set_xticks([]); a.set_yticks([]); a.set_xlabel('t-SNE 1'); a.set_ylabel('t-SNE 2'); [s.set_visible(False) for s in a.spines.values()]
fig.suptitle('Dolphin whistles in the OpenWhistle wav2vec2 embedding (layer 4) → PCA 50 → t-SNE', x=0.01, ha='left', fontsize=14, weight='bold')
fig.text(0.01, 0.005, 'Labelled = expert-annotated clips cut to the whistle. Unlabelled = detector events (0.4 s windows, so more background), labelled by year only. t-SNE distances between far-apart groups are not meaningful.', fontsize=8.5, color='#666666')
fig.tight_layout(rect=(0, 0.02, 1, 0.96)); fig.savefig('/Users/matt/.claude/jobs/8f945097/tmp/share/tsne_whistles.png', dpi=150); print('saved')
# how much do unlabelled points sit among labelled ones? nearest-labelled-neighbour type for unlabelled points, per year
from sklearn.neighbors import NearestNeighbors
nn = NearestNeighbors(n_neighbors=10).fit(Z[L.index]); dU, iU = nn.kneighbors(Z[U.index]); dL, _ = NearestNeighbors(n_neighbors=11).fit(Z[L.index]).kneighbors(Z[L.index])
print('median distance to 10th labelled neighbour: labelled', np.median(dL[:, 10]).round(2), '| unlabelled', np.median(dU[:, 9]).round(2))
lt = L.type.to_numpy(); maj = pd.Series([pd.Series(lt[r]).mode()[0] for r in iU], index=U.index)
print(pd.crosstab(U.year, maj, normalize='index').round(2).to_string())
