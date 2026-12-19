import glob, numpy as np, pandas as pd, pyarrow.parquet as pq, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import spectrogram
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; M = pd.read_parquet(f'{C}/all162k_meta.parquet'); M['isl'] = pd.read_parquet(f'{C}/all162k_islands.parquet').isl.to_numpy()
pick = M[M.isl.isin([7, 12, 13, 19])].sample(16, random_state=1)
fig, ax = plt.subplots(4, 4, figsize=(20, 12)); ax = ax.ravel()
for a, (i, r) in zip(ax, pick.iterrows()):
    seg, t0 = r.id.split('@'); d = pq.read_table(f'/Users/matt/Worker/data/delphi-labels/{seg.split("/")[0]}.parquet', columns=['segment', 't0', 'clip_44k_int16']).to_pandas()
    x = d[(d.segment == seg) & ((d.t0 - float(t0)).abs() < .06)].iloc[0]; y = np.frombuffer(x.clip_44k_int16, np.int16).astype(np.float32) / 32767
    f, t, S = spectrogram(y, 44100, nperseg=512, noverlap=384); Sd = 10 * np.log10(S + 1e-12); a.pcolormesh(t, f / 1000, Sd, shading='auto', cmap='magma', vmin=np.percentile(Sd, 35)); a.set_ylim(0, 22)
    a.set_title(f'region {r.isl} · {r.year} {r.hydrophone.replace("channel_", "ch")} · {len(y) / 44100:.1f} s', fontsize=10, loc='left')
fig.suptitle('16 random events from the orange "whistle bout" regions (7, 12, 13, 19); y = kHz, x = s', x=0.01, ha='left', fontsize=14, weight='bold'); fig.tight_layout(); fig.savefig('share/bout_check.png', dpi=85)
