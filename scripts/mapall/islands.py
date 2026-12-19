import glob, numpy as np, pandas as pd, pyarrow.parquet as pq, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sklearn.cluster import KMeans; from scipy.signal import spectrogram
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; M = pd.read_parquet(f'{C}/all162k_meta.parquet'); Y = np.load(f'{C}/all162k_tsne.npy')
Us = [np.load(f, allow_pickle=True) for f in sorted(glob.glob('/Users/matt/Worker/data/delphi-models/w2v_unlabelled/*.npz'))]
U = pd.DataFrame({c: np.concatenate([u[c] for u in Us]) for c in ['segment', 't0', 't1', 'det_conf']}); U['dur'] = U.t1 - U.t0
nl = int(M.type.notna().sum()); M.loc[nl:, 'dur'] = U.dur.to_numpy(); M.loc[nl:, 'det_conf'] = U.det_conf.to_numpy()
km = KMeans(30, n_init=4, random_state=0).fit(Y); M['isl'] = km.labels_
cent = km.cluster_centers_; order = np.lexsort((cent[:, 0], -np.round(cent[:, 1] / 15)))   # number islands top-left to bottom-right
ren = {o: i + 1 for i, o in enumerate(order)}; M['isl'] = M.isl.map(ren); cent = cent[order]
g = M.groupby('isl'); S = pd.DataFrame({'n': g.size(), 'labelled%': g.type.apply(lambda s: s.notna().mean() * 100).round(0),
    'top_label': g.type.agg(lambda s: s.dropna().mode().iat[0].replace('SW_', '') if s.notna().sum() > 20 else ''),
    'main_year': g.year.agg(lambda s: s[s > 0].mode().iat[0] if (s > 0).any() else 0), 'year_purity%': g.year.agg(lambda s: (s[s > 0] == s[s > 0].mode().iat[0]).mean() * 100 if (s > 0).any() else 0).round(0),
    'main_hyd': g.hydrophone.agg(lambda s: s.mode().iat[0].replace('channel_', 'ch')), 'dur_s': g.dur.median().round(2), 'det_conf': g.det_conf.median().round(3)})
print(S.to_string()); S.to_csv('mapall/islands.csv')
# one example spectrogram per island: the unlabelled point nearest the island centre (labelled-only islands use a labelled clip's absence -> skip)
seg2file = {}
for f in glob.glob('/Users/matt/Worker/data/delphi-labels/*.parquet'): seg2file[f.split('/')[-1].replace('.parquet', '')] = f
fig, ax = plt.subplots(5, 6, figsize=(21, 15)); ax = ax.ravel()
for k in range(1, 31):
    a = ax[k - 1]; ix = np.where((M.isl == k) & (M.year > 0))[0]
    if not len(ix): a.set_title(f'{k}: labelled only'); a.axis('off'); continue
    j = ix[np.argmin(((Y[ix] - cent[k - 1]) ** 2).sum(1))]; seg, t0 = M.id.iat[j].split('@'); shard = seg.split('/')[0]
    d = pq.read_table(seg2file[shard], columns=['segment', 't0', 'clip_44k_int16']).to_pandas(); r = d[(d.segment == seg) & ((d.t0 - float(t0)).abs() < .06)].iloc[0]
    y = np.frombuffer(r.clip_44k_int16, np.int16).astype(np.float32) / 32767; f_, t_, Sx = spectrogram(y, 44100, nperseg=512, noverlap=384); Sd = 10 * np.log10(Sx + 1e-12)
    a.pcolormesh(t_, f_ / 1000, Sd, shading='auto', cmap='magma', vmin=np.percentile(Sd, 35)); a.set_ylim(0, 22)
    s = S.loc[k]; a.set_title(f'island {k} · n={s.n:,} · {int(s.main_year) or "lab."} {s.main_hyd}\n{s.top_label or "no labels"} · {s.dur_s}s · det {s.det_conf}', fontsize=9, loc='left'); a.tick_params(labelsize=7)
fig.suptitle('One example per map region (the detection nearest the region centre); y = kHz (0–22), x = s', x=0.01, ha='left', fontsize=14, weight='bold'); fig.tight_layout(); fig.savefig('share/islands_examples.png', dpi=90)
# region-number overlay map
fig, a = plt.subplots(figsize=(12, 9)); a.scatter(Y[::3, 0], Y[::3, 1], s=.3, c=M.isl.to_numpy()[::3] % 10, cmap='tab10', lw=0, rasterized=True)
for k in range(1, 31): a.text(*cent[k - 1], str(k), fontsize=12, weight='bold', ha='center', va='center', bbox=dict(boxstyle='circle,pad=0.2', fc='white', ec='#191919'))
a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]; a.set_title('Map regions 1–30 (k-means on the t-SNE layout)', loc='left', fontsize=13, weight='bold')
fig.savefig('share/islands_numbered.png', dpi=100, bbox_inches='tight'); M[['id', 'isl']].to_parquet(f'{C}/all162k_islands.parquet')
