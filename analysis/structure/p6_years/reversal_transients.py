# Physical test for time reversal: impulsive sounds (snapping shrimp) rise fast and decay slowly in real audio.
import numpy as np, pandas as pd, pyarrow.parquet as pq
from scipy.signal import butter, sosfiltfilt, hilbert, find_peaks
from concurrent.futures import ProcessPoolExecutor
SR = 44100; SOS = butter(6, [12000, 21000], 'bandpass', fs=SR, output='sos')
def asym(y):
    x = sosfiltfilt(SOS, y); e = np.abs(hilbert(x)); e = np.convolve(e, np.ones(5) / 5, 'same'); base = np.median(e)
    pk, _ = find_peaks(e, height=20 * base, distance=int(.01 * SR)); out = []
    for p in pk:
        if p < 400 or p > len(e) - 400: continue
        h = e[p]; lvl = base + .2 * (h - base)
        pre = e[p - 400:p][::-1]; post = e[p:p + 400]
        r = np.argmax(pre < lvl); dcy = np.argmax(post < lvl)
        if r > 0 and dcy > 0: out.append(np.log(dcy / r))
    return out
def work(args):
    shard, rows = args
    d = pq.read_table(f'/Users/matt/Worker/data/delphi-labels/{shard}.parquet', columns=['segment', 't0', 'clip_44k_int16']).to_pandas(); res = []
    for grp, seg, t0 in rows:
        x = d[(d.segment == seg) & ((d.t0 - t0).abs() < .06)]
        if len(x): res += [(grp, v) for v in asym(np.frombuffer(x.iloc[0].clip_44k_int16, np.int16).astype(np.float32) / 32767)]
    return res
if __name__ == '__main__':
    U = pd.read_parquet('contour/verify_U.parquet'); U['grp'] = U.year.astype(str) + ' ' + U.hydrophone.str.replace('channel_', 'ch')
    S = pd.concat([g.sample(min(250, len(g)), random_state=0) for _, g in U.groupby('grp')]); S['seg'] = S.id.str.split('@').str[0]; S['t0'] = S.id.str.split('@').str[1].astype(float)
    with ProcessPoolExecutor(10) as ex: R = pd.DataFrame([r for o in ex.map(work, [(s, list(zip(g.grp, g.seg, g.t0))) for s, g in S.groupby('shard')]) for r in o], columns=['grp', 'la'])
    print('Impulse shape, log(decay time / rise time): > 0 = sharp onset + slow tail (normal), < 0 = slow build + sharp end (reversed)')
    print(R.groupby('grp').la.agg(n='size', median='median', share_normal=lambda s: (s > 0).mean()).round(2).to_string())
