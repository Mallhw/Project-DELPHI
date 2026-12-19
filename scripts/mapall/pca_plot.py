import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; M = pd.read_parquet(f'{C}/all162k_meta.parquet'); E = np.load(f'{C}/all162k_raw.npy')
rng = np.random.default_rng(0); p = PCA(10, random_state=0).fit(E[rng.choice(len(E), 30000, replace=False)]); Z = p.transform(E); ev = p.explained_variance_ratio_
TY = {'SW_Luna': ('Luna', '#257de0'), 'SW_Neo': ('Neo', '#f47230'), 'SW_Nikita': ('Nikita', '#00b894'), 'NSW_1': ('NSW 1', '#f2a600'), 'SW_Yosefa': ('Yosefa', '#ee7fac'), 'SW_Nana': ('Nana', '#008a17'), 'SW_Dana': ('Dana', '#6a4ce2'), 'SW_Shy': ('Shy', '#ec4647')}
YR = {2019: '#84b9f3', 2020: '#519ced', 2021: '#257de0', 2023: '#1b64be', 2024: '#0f4a96'}
L = M.type.notna(); fig = plt.figure(figsize=(20, 11), facecolor='white'); gs = fig.add_gridspec(2, 5, height_ratios=[1.35, 1], hspace=.32, wspace=.25)
a = fig.add_subplot(gs[0, :2]); a.scatter(Z[~L, 0], Z[~L, 1], s=1, c='#ececec', lw=0, rasterized=True)
for t, (nm, col) in TY.items():
    ix = np.where(M.type == t)[0]; a.scatter(Z[ix, 0], Z[ix, 1], s=3, c=col, lw=0, alpha=.7, label=nm, rasterized=True)
a.set_title('A. Labelled whistles by expert label (grey = all unlabelled)', loc='left'); a.legend(markerscale=4, fontsize=9, frameon=False, ncol=2, loc='upper right')
a.set_xlabel(f'PC1 ({ev[0]:.0%} of variance)'); a.set_ylabel(f'PC2 ({ev[1]:.0%})'); a.spines[['top', 'right']].set_visible(False); xl, yl = a.get_xlim(), a.get_ylim()
c = fig.add_subplot(gs[0, 2:4]); cols = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17']; uu = np.where(M.year > 0)[0]
for k in range(10):
    pass
c.bar(range(1, 11), ev * 100, color='#257de0'); c.set_xlabel('principal component'); c.set_ylabel('% of variance'); c.set_title('B. Variance per component', loc='left'); c.spines[['top', 'right']].set_visible(False)
for i, y in enumerate(YR):
    b = fig.add_subplot(gs[1, i]); b.scatter(Z[:, 0][::5], Z[:, 1][::5], s=.5, c='#ececec', lw=0, rasterized=True)
    ix = np.where(M.year == y)[0]; ix = rng.choice(ix, min(len(ix), 8000), replace=False); b.scatter(Z[ix, 0], Z[ix, 1], s=1.5, c='#257de0', lw=0, alpha=.5, rasterized=True)
    b.set_title(f'{chr(67 + i)}. Unlabelled {y} (n={int((M.year == y).sum()):,})', loc='left', fontsize=10); b.set_xlim(xl); b.set_ylim(yl); b.set_xticks([]); b.set_yticks([]); b.set_xlabel('PC1'); b.set_ylabel('PC2' if i == 0 else '')
fig.suptitle(f'PCA of all {len(M):,} whistles (dolphin wav2vec2, layer 4): a straight projection, no t-SNE', x=0.01, ha='left', fontsize=15, weight='bold')
fig.savefig('share/pca_all_whistles.png', dpi=120, bbox_inches='tight')
# what does PC1/PC2 track?
print('var PC1-10', (ev * 100).round(1)); print(pd.DataFrame({'PC1': Z[:, 0], 'PC2': Z[:, 1], 'g': M.group}).groupby('g').median().round(1).to_string())
