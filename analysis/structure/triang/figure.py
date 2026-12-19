import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, 'structure/triang'); from gcc import load, SR
from scipy.signal import spectrogram
T = pd.read_parquet('structure/triang/whistle_tdoa.parquet'); thr = T.coh_null.quantile(.99); G = T[T.coh > thr]; P = pd.read_parquet('structure/triang/pairs.parquet')
K = pd.read_parquet('structure/triang/confirmed.parquet'); K['pair'] = K.fa + '|' + K.ra.astype(str)
cc = [f'c{i}' for i in range(30)]
spread = G.groupby('pair').tau.agg(lambda s: np.ptp(s)); n = G.groupby('pair').size(); pick = (spread * (n >= 8)).sort_values(ascending=False).index[:2]
fig = plt.figure(figsize=(16, 10)); gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, .9])
for i, p in enumerate(pick):
    r = K[K.pair == p].iloc[0]; a = load((r.fa, [r.ra]))[(r.fa, r.ra)][0] if r.ch_a == 'channel_0' else load((r.fb, [r.rb]))[(r.fb, r.rb)][0]
    ax = fig.add_subplot(gs[i, :]); f, t, S = spectrogram(a, SR, nperseg=1024, noverlap=768); D = 10 * np.log10(S + 1e-14)
    ax.pcolormesh(t, f / 1000, D, shading='auto', cmap='gray_r', vmin=np.percentile(D, 50), vmax=np.percentile(D, 99.7)); ax.set_ylim(2, 20)
    g = G[G.pair == p]; norm = plt.Normalize(-18, 18)
    for _, w in g.iterrows(): ax.plot(np.linspace(w.ts, w.te, 30), w[cc].to_numpy(float), color=plt.cm.coolwarm(norm(w.tau)), lw=3)
    sm = plt.cm.ScalarMappable(norm=norm, cmap='coolwarm'); cb = fig.colorbar(sm, ax=ax, pad=.01); cb.set_label('arrival delay ch1 − ch0 (ms)\n−17 ≈ near ch1 side, +17 ≈ near ch0 side', fontsize=8)
    ax.set_title(f'{int(r.year)} · {r.dur:.1f} s window · {len(g)} located whistles; colour = direction', loc='left', fontsize=10); ax.set_ylabel('kHz'); ax.set_xlabel('s')
ax = fig.add_subplot(gs[2, 0]); b = np.linspace(0, 30, 61)
ss = P[P.same_shape & (P.gap > .25) & (P.gap < 3)].dtau; ds = P[~P.same_shape & (P.gap > .25) & (P.gap < 3)].dtau; rf = P[P.same_shape & (P.gap > 0) & (P.gap < .25)].dtau
ax.hist(ds, b, density=True, alpha=.55, color='#888', label=f'different shape, 0.25–3 s apart (n={len(ds)})'); ax.hist(ss, b, density=True, histtype='step', lw=2.5, color='#f47230', label=f'same shape, 0.25–3 s apart (n={len(ss)})')
ax.hist(rf, b, density=True, histtype='step', lw=2, ls='--', color='#257de0', label=f'loops of one whistle <0.25 s (n={len(rf)})'); ax.set_xlim(0, 30); ax.set_yscale('log')
ax.set_xlabel('difference in arrival delay between the two whistles (ms)'); ax.set_ylabel('density (log)'); ax.legend(fontsize=8, frameon=False); ax.set_title('Same-shape whistles come from the same place; different shapes do not', loc='left', fontsize=10)
ax = fig.add_subplot(gs[2, 1]); bg = K.copy(); bg['bgd'] = np.where(K.ch_a == 'channel_0', -1, 1) * (K.l1 + K.l2) / 2
ax.hist(G.tau, np.linspace(-25, 25, 51), color='#257de0', alpha=.7, label=f'located whistles (n={len(G)})'); ax.hist(bg.bgd, np.linspace(-25, 25, 51), histtype='step', color='k', lw=2, label='background (shrimp) per window')
ax.axvline(-17.5, ls=':', color='k'); ax.axvline(17.5, ls=':', color='k'); ax.set_xlabel('arrival delay ch1 − ch0 (ms)'); ax.legend(fontsize=8, frameon=False)
ax.set_title('All delays fall inside ±17.5 ms → hydrophones ≈ 26 m apart', loc='left', fontsize=10)
fig.suptitle('Locating whistles with two simultaneous hydrophones (OpenWhistle 2023–24, 46 windows, 7.7 min)', x=.01, ha='left', weight='bold'); fig.tight_layout(); fig.savefig('structure/triang/triangulation.png', dpi=80)
