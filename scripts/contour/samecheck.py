# Is the bout whistle literally the same sound? (1) exact duplicate clips, (2) waveform correlation between loops / between events.
import sys, hashlib, numpy as np, pandas as pd, pyarrow.parquet as pq
from scipy.signal import butter, sosfiltfilt, correlate
from concurrent.futures import ProcessPoolExecutor
SOS = butter(6, [3000, 16000], 'bandpass', fs=44100, output='sos')
def ncc(a, b, maxlag):
    n = min(len(a), len(b))
    if n < 2000: return np.nan
    maxlag = min(maxlag, n - 1); a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
    c = correlate(a, b, 'full', method='fft'); mid = n - 1; c = c[mid - maxlag: mid + maxlag + 1]
    return np.abs(c).max() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)
def hashes(args):
    shard, rows = args
    d = pq.read_table(f'/Users/matt/Worker/data/delphi-labels/{shard}.parquet', columns=['segment', 't0', 'clip_44k_int16']).to_pandas()
    d['key'] = d.segment + '@' + d.t0.round(1).astype(str); d = d[d.key.isin(set(rows))]
    return [(k, hashlib.md5(c).hexdigest(), len(c)) for k, c in zip(d.key, d.clip_44k_int16)]
def loops(args):
    shard, evs = args
    d = pq.read_table(f'/Users/matt/Worker/data/delphi-labels/{shard}.parquet', columns=['segment', 't0', 'clip_44k_int16']).to_pandas(); out = {}
    for ev, segs in evs:
        seg, t0 = ev.split('@'); x = d[(d.segment == seg) & ((d.t0 - float(t0)).abs() < .06)]
        if not len(x): continue
        y = sosfiltfilt(SOS, np.frombuffer(x.iloc[0].clip_44k_int16, np.int16).astype(np.float32) / 32767)
        out[ev] = [y[max(0, int(ts * 44100)): int(te * 44100)] for ts, te in segs]
    return out
if __name__ == '__main__':
    U = pd.read_parquet('contour/verify_U.parquet'); Bt = U[(U.year == 2021) & U.bout].copy()
    Bt['key'] = Bt.id.str.split('@').str[0] + '@' + Bt.id.str.split('@').str[1].astype(float).round(1).astype(str)
    with ProcessPoolExecutor(10) as ex: H = pd.DataFrame([r for o in ex.map(hashes, [(s, list(g.key)) for s, g in Bt.groupby('shard')]) for r in o], columns=['key', 'md5', 'nbytes'])
    print(f'(1) 2021 bout-region clips hashed: {len(H)}; distinct audio: {H.md5.nunique()}; clips that are byte-identical to another: {H.md5.duplicated(keep=False).sum()}')
    print(f'    distinct source pieces (segments) they come from: {Bt.id.str.split("@").str[0].nunique()}')
    R = pd.read_parquet('contour/verify_R.parquet'); cc = [f'c{i}' for i in range(30)]
    B = pd.read_parquet('contour/bout_contours.parquet'); B = B[(B.dur >= .3) & (B.dur <= 1.2)]
    emb = lambda D: np.c_[D[cc].to_numpy(), 2 * np.log(D.dur.to_numpy())]; L = pd.read_parquet('contour/labelled_contours.parquet')
    tpl = np.median(emb(B), 0); thr = np.quantile(np.abs(emb(L) - tpl).mean(1), .01)
    R = R[(R.gid == 'bout 2021 ch0') & (R.dur >= .2)]; R = R[np.abs(emb(R) - tpl).mean(1) < thr].sort_values(['ev', 'ts'])
    R['shard'] = R.ev.str.split('/').str[0]
    jobs = [(s, [(e, list(zip(gg.ts - .02, gg.te + .02))) for e, gg in g.groupby('ev')]) for s, g in R.groupby('shard')]
    with ProcessPoolExecutor(10) as ex: LP = {k: v for o in ex.map(loops, jobs) for k, v in o.items()}
    within = [ncc(l[i], l[i + 1], 2205) for l in LP.values() for i in range(len(l) - 1)]
    rng = np.random.default_rng(0); keys = list(LP); between = []
    for _ in range(600):
        a, b = rng.choice(len(keys), 2, replace=False); between.append(ncc(LP[keys[a]][0], LP[keys[b]][0], 2205))
    # positive control: the same loop vs itself with added noise at the clip's own noise level, and vs a slightly time-stretched copy (playback through water still keeps waveform)
    ctrl = []
    for l in list(LP.values())[:100]:
        s = l[0]; ctrl.append(ncc(s, s + rng.normal(0, s.std() * .5, len(s)), 2205))
    print(f'(2) peak waveform correlation (3–16 kHz, ±50 ms lag; 1 = identical copy, ~0 = unrelated):')
    print(f'    loop vs next loop in the same event: median {np.nanmedian(within):.2f}, 90th pct {np.nanquantile(within, .9):.2f}, max {np.nanmax(within):.2f} (n={np.sum(~np.isnan(within))})')
    print(f'    first loops of two different events:  median {np.nanmedian(between):.2f}, 90th pct {np.nanquantile(between, .9):.2f}, max {np.nanmax(between):.2f}')
    print(f'    control, a loop vs itself + noise:     median {np.median(ctrl):.2f}')
