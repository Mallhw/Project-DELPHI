# Put the 12 browser bouts side by side with the labelled (known-dolphin) whistles, same tracker, same axes.
import sys, io, glob, numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, 'contour'); from track import track, runs, feat
from sklearn.neighbors import NearestNeighbors
cc = [f'c{i}' for i in range(30)]
L = pd.read_parquet('contour/labelled_contours.parquet'); L = L[(L.dur >= .2)].reset_index(drop=True)
X = lambda D: np.c_[D[cc].to_numpy(), 2 * np.log(D.dur.to_numpy())[:, None]]
XL = X(L); nn = NearestNeighbors(n_neighbors=2).fit(XL); dLL = nn.kneighbors(XL)[0][:, 1]   # labelled→nearest other labelled
PICK = [3, 4, 5, 28, 29, 30, 53, 54, 55, 78, 79, 80]; BD = '/Users/matt/Worker/data/delphi-models/maps/bouts'
rows, crops = [], {}
for b in PICK:
    y, sr = sf.read(f'{BD}/bout_{b:03d}.wav', dtype='float32'); R = [(tt, ff) for tt, ff in runs(*track(y, sr)) if .3 <= tt[-1] - tt[0] <= 1.2]
    if not R: rows.append(dict(bout=b, n=0)); continue
    F = pd.DataFrame([dict(dur=feat(tt, ff)[1], **{f'c{i}': v for i, v in enumerate(feat(tt, ff)[0])}) for tt, ff in R])
    d, i = nn.kneighbors(X(F), n_neighbors=1); d, i = d[:, 0], i[:, 0]
    k = int(np.argmin(np.abs(F.dur - F.dur.median())))            # a typical rendition to show
    t0 = R[k][0][0]; a = max(0, int((t0 - .1) * sr)); crops[b] = (y[a:a + int(1.3 * sr)], sr)
    med = F[cc].median().to_numpy(); dm, im = nn.kneighbors(X(pd.DataFrame([dict(dur=F.dur.median(), **dict(zip(cc, med)))])), n_neighbors=1)
    rows.append(dict(bout=b, n=len(F), start=med[0], end=med[-1], dur=F.dur.median(), nn_type=L.type[im[0, 0]], nn_id=L.id[im[0, 0]], nn_dist=dm[0, 0],
                     pct=(dLL < dm[0, 0]).mean(), rend_pct_med=np.median([(dLL < v).mean() for v in d]),
                     votes=pd.Series(L.type[i].str.replace('SW_', '')).value_counts().to_dict(), med=med))
T = pd.DataFrame(rows); T.drop(columns='med').to_csv('contour/bouts_vs_labelled.csv', index=False)
print(T.drop(columns=['med', 'nn_id']).round(2).to_string(index=False))
print(f'\nlabelled→nearest-labelled distance: median {np.median(dLL):.2f}, 95th pct {np.quantile(dLL, .95):.2f}, 99th {np.quantile(dLL, .99):.2f}')
# representative (medoid) whistle per known type
types = ['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'SW_Dana', 'SW_Shy']
med_ids = {}
for ty in types:
    g = L[L.type == ty].sample(min(400, (L.type == ty).sum()), random_state=0); Z = X(g)
    med_ids[ty] = g.id.iloc[np.argmin(((Z[:, None] - Z[None]) ** 2).sum(-1) ** .5 .sum(1) if False else np.sqrt(((Z[:, None] - Z[None]) ** 2).sum(-1)).sum(1))]
need = set(med_ids.values()) | set(T.nn_id.dropna()); aud = {}
for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet')):
    t = pq.read_table(f, columns=['whistle_name', 'audio']); names = t.column('whistle_name').to_pylist()
    for j, n in enumerate(names):
        if n in need: y, sr = sf.read(io.BytesIO(t.column('audio')[j].as_py()['bytes']), dtype='float32'); aud[n] = (y if y.ndim == 1 else y.mean(1), sr)
def spec(a, y, sr, title):
    a.specgram(y, NFFT=512, Fs=sr, noverlap=384, cmap='magma', vmin=-130 if False else None); a.set_ylim(0, 16000); a.set_xlim(0, 1.3)
    a.set_yticks([0, 4000, 8000, 12000, 16000]); a.set_yticklabels(['0', '4', '8', '12', '16']); a.set_title(title, fontsize=10, loc='left'); a.tick_params(labelsize=8)
def norm(y): y = y - y.mean(); return y / (np.abs(y).max() + 1e-9)
# FIGURE 1: spectrogram line-up
fig, ax = plt.subplots(3, 7, figsize=(21, 9)); 
for a, ty in zip(ax[0], types):
    y, sr = aud[med_ids[ty]]; spec(a, norm(y), sr, f"known: {ty.replace('SW_', '')}")
    for s in a.spines.values(): s.set_color('#257de0'); s.set_linewidth(3)
for a, (_, r) in zip(list(ax[1]) + list(ax[2]), T[T.n > 0].iterrows()):
    y, sr = crops[r.bout]; spec(a, norm(y), sr, f"bout #{r.bout} · closest: {r.nn_type.replace('SW_', '')}")
    for s in a.spines.values(): s.set_color('#f47230'); s.set_linewidth(3)
for a in ax.ravel()[7 + (T.n > 0).sum():]: a.axis('off')
for a in ax[:, 0]: a.set_ylabel('pitch (kHz)')
fig.suptitle('Top (blue): a typical whistle of each known dolphin. Below (orange): one rendition from each browser bout. Same axes: 0–16 kHz, 1.3 s',
             x=.01, ha='left', fontsize=13, weight='bold'); fig.tight_layout(); fig.savefig('share/bouts_vs_known_lineup.png', dpi=80)
# FIGURE 2: each bout's contour vs its single closest labelled whistle
fig, ax = plt.subplots(3, 4, figsize=(18, 11), sharey=True); u = np.linspace(0, 1, 30)
for a, (_, r) in zip(ax.ravel(), T.iterrows()):
    if not r.n: a.set_title(f'bout #{r.bout}: no clean rendition', fontsize=10, loc='left'); continue
    nl = L[L.id == r.nn_id].iloc[0]
    for _, g in L[L.type == r.nn_type].sample(40, random_state=1).iterrows(): a.plot(np.linspace(0, g.dur, 30), g[cc].to_numpy(float), color='#257de0', alpha=.12, lw=1)
    a.plot(np.linspace(0, nl.dur, 30), nl[cc].to_numpy(float), color='#257de0', lw=2.5, label=f"closest labelled ({r.nn_type.replace('SW_', '')})")
    a.plot(np.linspace(0, r.dur, 30), r.med, color='#f47230', lw=3, label=f'bout #{r.bout} (median of {r.n})')
    a.set_title(f"#{r.bout}: farther than {r.pct:.0%} of known-to-known gaps", fontsize=10, loc='left'); a.legend(fontsize=8, frameon=False, loc='upper left')
    a.set_ylim(2, 16); a.grid(alpha=.2)
for a in ax[:, 0]: a.set_ylabel('pitch (kHz)')
for a in ax[-1]: a.set_xlabel('time (s)')
fig.suptitle("Each bout's contour (orange) vs the single most similar labelled whistle (bold blue) and 40 other whistles of that dolphin (faint blue)",
             x=.01, ha='left', fontsize=13, weight='bold'); fig.tight_layout(); fig.savefig('share/bouts_vs_known_overlay.png', dpi=80)
