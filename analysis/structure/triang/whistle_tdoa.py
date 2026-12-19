# Step 2: multi-whistle tracker + per-whistle delay (ch1 arrival minus ch0 arrival) from pitch-masked, PHAT-weighted cross-spectra.
import sys, numpy as np, pandas as pd; sys.path.insert(0, 'structure/triang'); from gcc import load, SR
from scipy.signal import stft, find_peaks, medfilt
from concurrent.futures import ProcessPoolExecutor
TAUS = np.arange(-25, 25.01, .02) / 1000
def tracks(y, fmin=3000, fmax=20000):
    f, t, Z = stft(y, SR, nperseg=1024, noverlap=768); P = 20 * np.log10(np.abs(Z) + 1e-12); b = (f >= fmin) & (f <= fmax); fb, Pb = f[b], P[b]
    act, done = [], []
    for j in range(len(t)):
        col = Pb[:, j]; base = np.median(col); pk, _ = find_peaks(col, height=base + 14, prominence=8, distance=int(500 / (fb[1] - fb[0])))
        used = set()
        for tr in act:
            if not len(pk): tr['miss'] += 1; continue
            k = np.argmin(np.abs(fb[pk] - tr['f'][-1]))
            if abs(fb[pk[k]] - tr['f'][-1]) < 700 and k not in used: tr['t'].append(t[j]); tr['f'].append(fb[pk[k]]); tr['miss'] = 0; used.add(k)
            else: tr['miss'] += 1
        for tr in [a for a in act if a['miss'] > 4]: done.append(tr)
        act = [a for a in act if a['miss'] <= 4]
        for k in range(len(pk)):
            if k not in used: act.append(dict(t=[t[j]], f=[fb[pk[k]]], miss=0))
    done += act; out = []
    for tr in done:
        tt, ff = np.array(tr['t']), np.array(tr['f'])
        if tt[-1] - tt[0] >= .2 and len(tt) >= 8 and np.ptp(ff) > 150: out.append((tt, medfilt(ff, 5)))   # drop flat lines (hum)
    return out
def masked_tdoa(xa, xb, tt, ff, t0=None, t1=None):
    f, t, A = stft(xa, SR, nperseg=8192, noverlap=8192 - 1024); _, _, B = stft(xb, SR, nperseg=8192, noverlap=8192 - 1024)
    sel = (t >= (tt[0] if t0 is None else t0)) & (t <= (tt[-1] if t1 is None else t1))
    if sel.sum() < 2: return np.nan, 0
    G, F = [], []
    for j in np.where(sel)[0]:
        fc = np.interp(t[j], tt, ff); m = np.abs(f - fc) < 600; g = A[m, j] * np.conj(B[m, j]); G.append(g / (np.abs(g) + 1e-12)); F.append(f[m])
    G, F = np.concatenate(G), np.concatenate(F); r = np.real(np.exp(-2j * np.pi * np.outer(TAUS, F)) @ G) / len(G)
    k = np.argmax(r); return TAUS[k] * 1000, r[k]
def work(row):
    A = load((row['fa'], [row['ra']])); A.update(load((row['fb'], [row['rb']])))
    a = A[(row['fa'], row['ra'])][0]; b = A[(row['fb'], row['rb'])][0]; n = min(len(a), len(b)); a, b = a[:n], b[:n]
    if row['ch_a'] == 'channel_1': a, b = b, a        # make a = ch0, b = ch1 -> tau = ch1 delay relative to ch0
    out = []; seen = []
    for src in (a, b):
        for tt, ff in tracks(src):
            if any(abs(tt[0] - s0) < .05 and abs(np.median(ff) - sf) < 400 for s0, sf in seen): continue
            seen.append((tt[0], np.median(ff)))
            tau, coh = masked_tdoa(a, b, tt, ff); mid = (tt[0] + tt[-1]) / 2
            t1, c1 = masked_tdoa(a, b, tt, ff, tt[0], mid); t2, c2 = masked_tdoa(a, b, tt, ff, mid, tt[-1])
            nb = np.roll(b, SR)                                                    # null: 1 s misaligned
            _, cn = masked_tdoa(a, nb, tt, ff)
            x = np.interp(np.linspace(tt[0], tt[-1], 30), tt, ff) / 1000
            out.append(dict(pair=f"{row['fa']}|{row['ra']}", year=row['year'], ts=tt[0], te=tt[-1], dur=tt[-1] - tt[0], tau=tau, coh=coh, tau_h1=t1, tau_h2=t2, coh_null=cn, bg=row['bg'], **{f'c{i}': v for i, v in enumerate(x)}))
    return out
if __name__ == '__main__':
    K = pd.read_parquet('structure/triang/confirmed.parquet'); K['bg'] = np.where(K.ch_a == 'channel_0', -1, 1) * (K.l1 + K.l2) / 2   # gcc lag = -(delay of b)
    with ProcessPoolExecutor(8) as ex: T = pd.DataFrame([r for o in ex.map(work, K.to_dict('records')) for r in o])
    T.to_parquet('structure/triang/whistle_tdoa.parquet')
    thr = T.coh_null.quantile(.99)
    print(f'whistle tracks: {len(T)} in {T.pair.nunique()} windows; match quality null 99th pct {thr:.2f}; real tracks above it: {np.mean(T.coh > thr):.0%}')
    G = T[T.coh > thr]; print(f'located whistles: {len(G)}; half-vs-half delay agreement: median |diff| {np.nanmedian(np.abs(G.tau_h1 - G.tau_h2)):.2f} ms, within 1 ms {np.mean(np.abs(G.tau_h1 - G.tau_h2) < 1):.0%}')
    print(f'delays span {G.tau.min():.1f} to {G.tau.max():.1f} ms; |delay| <= 18 ms: {np.mean(G.tau.abs() <= 18):.0%}')
