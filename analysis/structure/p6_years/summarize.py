import sys, numpy as np, pandas as pd, pyarrow.parquet as pq, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import spectrogram
sys.path.insert(0, 'structure/p6_years'); from common import cc
A = pd.read_parquet('structure/p6_years/clustered.parquet'); C = pd.read_csv('structure/p6_years/clusters.csv').set_index('cl')
G = ['labelled', '2019 ch0', '2020 ch0', '2021 ch0', '2023 ch0', '2023 ch1', '2024 ch0', '2024 ch1']
UPS = [1, 7, 8, 13, 14, 16, 18, 19, 20, 21, 23, 24]   # 2021 multi-loop upsweep family (upsweep-template share >= .5 or same shape, 2021-only)
FAM = {'A: ~7.7 kHz-start upsweep (2021-24)': [73, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93],
       'B: short 9.3-10.6 kHz upsweep (2023-24)': [60, 61, 62, 63, 64, 65, 67],
       'C: long rise to ~14 kHz (2021)': [0],
       'D: low rise 3.3->7.9 kHz (2021)': [22],
       'E: flat ~10 kHz (2023 ch0 only)': [56, 68],
       'F: 7.6 kHz rise-then-drop (2023-24)': [15, 66],
       'G: 5.8->8.5 kHz rise (2024 ch1)': [32]}
def cat(c):
    if c < 0: return 'unclustered'
    if c in UPS: return '2021 multi-loop upsweep'
    for k, v in FAM.items():
        if c in v: return 'new ' + k.split(':')[0]
    if C.loc[c, 'lab_share'] >= .3: t = eval(C.loc[c, 'lab_types']); n = max(t, key=t.get); return (n[3:] if n.startswith('SW_') else n) + '-like'
    if C.loc[c, 'lab_share'] < .1: return 'other unmatched'
    return 'mixed / weakly matched'
A['cat'] = A.cl.map(cat)
S = (pd.crosstab(A.grp, A.cat, normalize='index') * 100).reindex(G).round(1); S.to_csv('structure/p6_years/category_share.csv')
pd.set_option('display.width', 250); print('== share of clean contours by category (%) =='); print(S.T.to_string())
# within-event repeats per family: among unlabelled events with >=2 contours that contain the family, P(>=2 family contours) vs family frequency
U = A[A.src == 'unl']; nev = U.groupby('ev').size(); multi = nev[nev >= 2].index; Um = U[U.ev.isin(multi)]
print('\n== within-event repetition (events with >=2 clean contours) ==')
reps = []
for name, cls in [('2021 multi-loop upsweep', UPS)] + list(FAM.items()):
    inf = Um.cl.isin(cls); k = inf.groupby(Um.ev).sum(); has = k[k >= 1]; p = inf.mean()
    obs = (has >= 2).mean(); n_other = (nev[has.index] - 1); exp = (1 - (1 - p) ** n_other).mean()
    g = A[A.cl.isin(cls)]; m = g[cc].median().to_numpy()
    rates = (g.groupby('grp').size() / A.groupby('grp').size() * 1000).reindex(G).fillna(0).round(1)
    reps.append(dict(family=name, n=len(g), labelled_share=round((g.src == 'lab').mean(), 3), start=round(m[0], 2), mid=round(m[15], 2), end=round(m[-1], 2), dur=round(g.dur.median(), 2),
                     events_with_it=len(has), repeat_obs=round(obs, 2), repeat_chance=round(exp, 2), **{f'/1000 {k}': v for k, v in rates.items()}))
Rp = pd.DataFrame(reps); print(Rp.to_string(index=False)); Rp.to_csv('structure/p6_years/families.csv', index=False)
# ---- figure: category share by group
order = ['Luna-like', 'Neo-like', 'Nikita-like', 'Dana-like', 'NSW_1-like', 'Nana-like', 'Yosefa-like', 'mixed / weakly matched', '2021 multi-loop upsweep'] + ['new ' + k.split(':')[0] for k in FAM] + ['other unmatched', 'unclustered']
order = [o for o in order if o in S.columns]; colors = plt.cm.tab20(np.linspace(0, 1, len(order)))
fig, ax = plt.subplots(figsize=(15, 6.5)); bottom = np.zeros(len(G))
for o, c in zip(order, colors):
    v = S[o].fillna(0).to_numpy(); ax.bar(G, v, bottom=bottom, color=c, label=o, edgecolor='white', linewidth=1); bottom += v
ax.set_ylabel('% of clean pitch contours'); ax.legend(bbox_to_anchor=(1.01, 1), loc='upper left', fontsize=9, frameon=False)
ax.set_title('What the whistles are, by year and hydrophone (clusters of pitch contours; "X-like" = cluster dominated by labelled X)', loc='left', weight='bold')
ax.text(0, -12, 'n contours: ' + ', '.join(f'{g} {n}' for g, n in A.groupby('grp').size().reindex(G).items()), fontsize=8)
fig.tight_layout(); fig.savefig('structure/p6_years/type_share_by_year.png', dpi=85); plt.close(fig)
# ---- gallery: one clean example per family (+ known references)
ex = []
for name, cls in list(FAM.items()) + [('2021 multi-loop upsweep', [21])]:
    g = A[A.cl.isin(cls) & (A.src == 'unl')].copy(); m = g[cc].median().to_numpy()
    g['score'] = np.abs(g[cc].to_numpy() - m).mean(1) + np.abs(np.log(g.dur / g.dur.median())); ex.append((name, g.sort_values('score').iloc[0]))
def fetch(args):
    shard, items = args; d = pq.read_table(f'/Users/matt/Worker/data/delphi-labels/{shard}.parquet', columns=['segment', 't0', 'clip_44k_int16']).to_pandas(); out = {}
    for ev in items:
        seg, t0 = ev.split('@'); x = d[(d.segment == seg) & ((d.t0 - float(t0)).abs() < .06)]; out[ev] = np.frombuffer(x.iloc[0].clip_44k_int16, np.int16).astype(np.float32) / 32767
    return out
if __name__ == '__main__':
    jobs = {}
    for _, r in ex: jobs.setdefault(r.ev.split('/')[0], []).append(r.ev)
    with ProcessPoolExecutor(8) as p: AU = {k: v for o in p.map(fetch, jobs.items()) for k, v in o.items()}
    fig, ax = plt.subplots(2, 4, figsize=(20, 8)); ax = ax.ravel()
    for a, (name, r) in zip(ax, ex):
        y = AU[r.ev]; a0 = max(0, int((r.ts - .4) * 44100)); y = y[a0: int((r.te + .4) * 44100)]
        f, t, Sx = spectrogram(y, 44100, nperseg=512, noverlap=448); D = 10 * np.log10(Sx + 1e-14)
        a.pcolormesh(t, f / 1000, D, shading='auto', cmap='magma', vmin=D.max() - 55, vmax=D.max()); a.set_ylim(2, 18)
        a.plot(np.linspace(r.ts - a0 / 44100, r.te - a0 / 44100, 30), r[cc].to_numpy(float), color='cyan', lw=1, alpha=.6)
        a.set_title(f'{name}\n{r.grp}', fontsize=9, loc='left'); a.set_xlabel('s'); a.set_ylabel('kHz')
    for a in ax[len(ex):]: a.axis('off')
    fig.suptitle('Candidate unlabelled whistle families: one typical example each (cyan = tracked contour)', x=.01, ha='left', weight='bold'); fig.tight_layout()
    fig.savefig('structure/p6_years/unknown_gallery.png', dpi=80)
